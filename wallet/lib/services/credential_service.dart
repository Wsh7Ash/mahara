import 'dart:convert';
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
