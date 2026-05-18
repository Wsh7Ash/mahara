const { DIDDocument } = require('./did');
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
