class DIDDocument {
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
