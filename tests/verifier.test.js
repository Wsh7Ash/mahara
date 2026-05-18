const Verifier = require('../verifier-lib/src/Verifier');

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
