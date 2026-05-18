import 'package:flutter/material.dart';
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
