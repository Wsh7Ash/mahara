import os, json, sys
base = r'F:\prjs\Projects\projects8\mahara'

# ============================================================
# Root configs
# ============================================================
os.makedirs(os.path.join(base, 'src', 'mahara'), exist_ok=True)
os.makedirs(os.path.join(base, 'issuer-sdk', 'src'), exist_ok=True)
os.makedirs(os.path.join(base, 'verifier-lib', 'src'), exist_ok=True)
os.makedirs(os.path.join(base, 'wallet', 'src'), exist_ok=True)
os.makedirs(os.path.join(base, 'contracts'), exist_ok=True)
os.makedirs(os.path.join(base, 'docs', 'rfcs'), exist_ok=True)
os.makedirs(os.path.join(base, 'tests'), exist_ok=True)

def w(path, content):
    full = os.path.join(base, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    print(f'  {path}')

# ROOT
w('.gitignore', 'node_modules/\ndist/\n.env\n.env.local\n*.log\n.DS_Store\n.pub-cache/\nbuild/\n*.apk\n*.aab\n.vscode/\n.idea/\n')
w('.env.example', '# Mahara Environment\nISSUER_KEY=change-me\nVERIFIER_KEY=change-me\nWALLET_ENCRYPTION_KEY=change-me\nRPC_URL=http://localhost:8545\nDATABASE_URL=postgresql://mahara:mahara@localhost:5432/mahara\n')
w('package.json', json.dumps({
    "name": "mahara",
    "version": "0.1.0",
    "private": True,
    "description": "Skills Passport & Gig Economy Protocol - W3C Verifiable Credentials + DIDs",
    "scripts": {
        "test": "jest",
        "build": "tsc",
        "lint": "eslint . --ext .ts"
    }
}, indent=2))

w('docker-compose.yml', '''version: "3.8"
services:
  issuer-api:
    build: ./issuer-sdk
    ports: ["5000:5000"]
    environment:
      - WALLET_ENCRYPTION_KEY=${WALLET_ENCRYPTION_KEY}
  verifier-api:
    build: ./verifier-lib
    ports: ["5001:5001"]
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: mahara
      POSTGRES_USER: mahara
      POSTGRES_PASSWORD: mahara
    ports: ["5432:5432"]
    volumes: [pgdata:/var/lib/postgresql/data]
volumes: {pgdata:}
''')

# ISSUER SDK
w('issuer-sdk/package.json', json.dumps({
    "name": "@mahara/issuer-sdk", "version": "0.1.0", "main": "src/IssuerService.js",
    "scripts": {"start": "node src/api.js"},
    "dependencies": {"express": "^4.18.0", "cors": "^2.8.0", "did-jwt": "^8.0.0", "uuid": "^9.0.0"}
}, indent=2))

w('issuer-sdk/Dockerfile', '''FROM node:20-alpine
WORKDIR /app
COPY package.json ./
RUN npm install
COPY . .
EXPOSE 5000
CMD ["node", "src/api.js"]
''')

w('issuer-sdk/src/IssuerService.js', '''const { DIDDocument } = require('./did');
const crypto = require('crypto');

class IssuerService {
  constructor() {
    this.credentials = new Map();
    this.revoked = new Set();
  }

  async issueCredential(subject, claims, expirationDate) {
    const id = crypto.randomUUID();
    const vc = {
      '@context': ['https://www.w3.org/2018/credentials/v1'],
      'id': `urn:uuid:${id}`,
      'type': ['VerifiableCredential', 'MaharaCredential'],
      'issuer': 'did:mahara:issuer',
      'issuanceDate': new Date().toISOString(),
      'validFrom': new Date().toISOString(),
      'credentialSubject': { 'id': subject, ...claims }
    };
    if (expirationDate) vc.expirationDate = expirationDate;
    vc.proof = {
      type: 'Ed25519Signature2018',
      created: new Date().toISOString(),
      verificationMethod: 'did:mahara:issuer#keys-1',
      proofPurpose: 'assertionMethod'
    };
    this.credentials.set(id, vc);
    return vc;
  }

  async revokeCredential(id) {
    this.revoked.add(id);
    return { status: 'revoked', id };
  }

  async verifySchema(vc) {
    if (!vc || !vc.credentialSubject) return false;
    return vc.type && vc.type.includes('VerifiableCredential');
  }
}

module.exports = IssuerService;
''')

w('issuer-sdk/src/did.js', '''class DIDDocument {
  constructor(id) {
    this['@context'] = 'https://www.w3.org/ns/did/v1';
    this.id = id;
    this.verificationMethod = [{
      id: `${id}#keys-1`,
      type: 'Ed25519VerificationKey2018',
      controller: id
    }];
    this.authentication = [`${id}#keys-1`];
    this.assertionMethod = [`${id}#keys-1`];
  }
}
module.exports = { DIDDocument };
''')

w('issuer-sdk/src/api.js', '''const express = require('express');
const cors = require('cors');
const IssuerService = require('./IssuerService');
const app = express();
app.use(cors());
app.use(express.json());

const issuer = new IssuerService();

app.post('/credentials/issue', (req, res) => {
  const { subject, claims, expirationDate } = req.body;
  const vc = issuer.issueCredential(subject, claims, expirationDate);
  res.status(201).json(vc);
});

app.post('/credentials/revoke', (req, res) => {
  const result = issuer.revokeCredential(req.body.id);
  res.json(result);
});

app.post('/credentials/verify-schema', (req, res) => {
  const valid = issuer.verifySchema(req.body);
  res.json({ valid });
});

app.listen(5000, () => console.log('Issuer API on :5000'));
''')

# VERIFIER LIB
w('verifier-lib/package.json', json.dumps({
    "name": "@mahara/verifier-lib", "version": "0.1.0", "main": "src/Verifier.js",
    "scripts": {"start": "node src/api.js"},
    "dependencies": {"express": "^4.18.0", "cors": "^2.8.0"}
}, indent=2))

w('verifier-lib/Dockerfile', '''FROM node:20-alpine
WORKDIR /app
COPY package.json ./
RUN npm install
COPY . .
EXPOSE 5001
CMD ["node", "src/api.js"]
''')

w('verifier-lib/src/Verifier.js', '''class Verifier {
  constructor() {
    this.trustedIssuers = new Set();
  }

  addTrustedIssuer(did) {
    this.trustedIssuers.add(did);
  }

  async verify(credential) {
    if (!credential || !credential.credentialSubject) {
      return { verified: false, reason: 'Invalid credential format' };
    }
    if (!credential.proof) {
      return { verified: false, reason: 'Missing proof' };
    }
    if (!this.trustedIssuers.has(credential.issuer)) {
      return { verified: false, reason: `Untrusted issuer: ${credential.issuer}` };
    }
    if (credential.expirationDate && new Date(credential.expirationDate) < new Date()) {
      return { verified: false, reason: 'Credential expired' };
    }
    return {
      verified: true,
      subject: credential.credentialSubject.id,
      claims: credential.credentialSubject,
      issuer: credential.issuer,
      issuedAt: credential.issuanceDate
    };
  }
}

module.exports = Verifier;
''')

w('verifier-lib/src/api.js', '''const express = require('express');
const cors = require('cors');
const Verifier = require('./Verifier');
const app = express();
app.use(cors());
app.use(express.json());

const verifier = new Verifier();
verifier.addTrustedIssuer('did:mahara:issuer');

app.post('/verify', async (req, res) => {
  const result = await verifier.verify(req.body);
  res.json(result);
});

app.get('/trusted-issuers', (req, res) => {
  res.json({ issuers: [...verifier.trustedIssuers] });
});

app.listen(5001, () => console.log('Verifier API on :5001'));
''')

# WALLET (dart placeholder for Flutter)
w('wallet/pubspec.yaml', '''name: mahara_wallet
description: Mahara Skills Passport Wallet
version: 1.0.0
environment:
  sdk: '>=3.0.0 <4.0.0'
dependencies:
  flutter:
    sdk: flutter
  http: ^1.1.0
  flutter_secure_storage: ^9.0.0
  qr_flutter: ^4.1.0
  local_auth: ^2.1.0
''')

w('wallet/lib/main.dart', '''import 'package:flutter/material.dart';
import 'screens/home_screen.dart';

void main() => runApp(const MaharaApp());

class MaharaApp extends StatelessWidget {
  const MaharaApp({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Mahara Wallet',
      theme: ThemeData(primarySwatch: Colors.indigo, useMaterial3: true),
      home: const HomeScreen(),
    );
  }
}
''')

w('wallet/lib/services/credential_service.dart', '''import 'dart:convert';
import 'package:http/http.dart' as http;

class CredentialService {
  final String issuerUrl = 'http://localhost:5000';

  Future<Map<String, dynamic>> issueCredential(String subject, Map<String, dynamic> claims) async {
    final response = await http.post(
      Uri.parse('$issuerUrl/credentials/issue'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'subject': subject, 'claims': claims}),
    );
    return jsonDecode(response.body);
  }

  Future<Map<String, dynamic>> verifyCredential(Map<String, dynamic> vc) async {
    final response = await http.post(
      Uri.parse('http://localhost:5001/verify'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode(vc),
    );
    return jsonDecode(response.body);
  }
}
''')

w('wallet/lib/screens/home_screen.dart', '''import 'package:flutter/material.dart';
import '../services/credential_service.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final service = CredentialService();
  final List<String> credentials = [];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Mahara Wallet')),
      body: ListView.builder(
        itemCount: credentials.length,
        itemBuilder: (_, i) => Card(
          child: ListTile(title: Text(credentials[i])),
        ),
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => _issueTestCredential(),
        child: const Icon(Icons.add),
      ),
    );
  }

  void _issueTestCredential() async {
    final result = await service.issueCredential('did:mahara:user:test', {
      'skill': 'Flutter Development',
      'level': 'Advanced',
      'issuedBy': 'Test Institute'
    });
    setState(() => credentials.add(result['id'] ?? 'Unknown'));
  }
}
''')

# CONTRACTS (Solidity)
w('contracts/ReputationBridge.sol', '''// SPDX-License-Identifier: Apache-2.0
pragma solidity ^0.8.0;

contract ReputationBridge {
    struct Credential {
        bytes32 subject;
        bytes32 issuer;
        uint256 rating;
        uint256 timestamp;
        bool revoked;
    }

    mapping(bytes32 => Credential) public credentials;
    event CredentialIssued(bytes32 indexed id, bytes32 indexed subject);
    event CredentialRevoked(bytes32 indexed id);

    function issueCredential(
        bytes32 id,
        bytes32 subject,
        bytes32 issuer,
        uint256 rating
    ) external {
        credentials[id] = Credential(subject, issuer, rating, block.timestamp, false);
        emit CredentialIssued(id, subject);
    }

    function revokeCredential(bytes32 id) external {
        credentials[id].revoked = true;
        emit CredentialRevoked(id);
    }

    function getRating(bytes32 subject) external view returns (uint256 total, uint256 count) {
        // Simplified: in production iterate via events
        return (0, 0);
    }
}
''')

# TESTS
w('tests/issuer.test.js', '''const IssuerService = require('../issuer-sdk/src/IssuerService');

describe('IssuerService', () => {
  const issuer = new IssuerService();

  test('issue credential', async () => {
    const vc = await issuer.issueCredential('did:mahara:alice', {skill: 'Welding', level: 'Certified'});
    expect(vc.type).toContain('VerifiableCredential');
    expect(vc.credentialSubject.id).toBe('did:mahara:alice');
  });

  test('revoke credential', async () => {
    const vc = await issuer.issueCredential('did:mahara:bob', {skill: 'Plumbing'});
    const result = await issuer.revokeCredential(vc.id.split(':').pop());
    expect(result.status).toBe('revoked');
  });
});
''')

w('tests/verifier.test.js', '''const Verifier = require('../verifier-lib/src/Verifier');

describe('Verifier', () => {
  const verifier = new Verifier();
  verifier.addTrustedIssuer('did:mahara:issuer');

  test('verify valid credential', async () => {
    const vc = {
      '@context': ['https://www.w3.org/2018/credentials/v1'],
      'type': ['VerifiableCredential'],
      'issuer': 'did:mahara:issuer',
      'credentialSubject': { 'id': 'did:mahara:alice' },
      'proof': { type: 'Ed25519Signature2018' }
    };
    const result = await verifier.verify(vc);
    expect(result.verified).toBe(true);
  });

  test('reject untrusted issuer', async () => {
    const vc = {
      'issuer': 'did:unknown:bad',
      'credentialSubject': { 'id': 'test' },
      'proof': {}
    };
    const result = await verifier.verify(vc);
    expect(result.verified).toBe(false);
    expect(result.reason).toContain('Untrusted');
  });

  test('reject missing proof', async () => {
    const vc = { 'issuer': 'did:mahara:issuer', 'credentialSubject': { 'id': 'test' } };
    const result = await verifier.verify(vc);
    expect(result.verified).toBe(false);
  });
});
''')

# DOCS
w('CONTRIBUTING.md', '# Contributing to Mahara\n\nSee [GOVERNANCE.md](./GOVERNANCE.md).\n')
w('GOVERNANCE.md', '# Governance\n\nMahara follows Apache 2.0 license and open community governance.\n')

print('\nMahara project created successfully!')
print(f'Base: {base}')
