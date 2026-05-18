const IssuerService = require('../issuer-sdk/src/IssuerService');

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
