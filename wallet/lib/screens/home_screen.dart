import 'package:flutter/material.dart';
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
