"""DeCerts HTTP Server running on AWS EC2."""
import json
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
import sys
sys.path.insert(0, '/home/ubuntu')
from decerts_mock_server import DeCertsMockServer
from decerts_x509 import generate_decert

SERVER = DeCertsMockServer()

class DeCertsHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(content_length)) if content_length else {}

        if self.path == '/register':
            result = SERVER.register_identity(
                public_key_pem=body.get('public_key_pem', ''),
                identifier=body.get('identifier', '')
            )
            self._respond(result)

        elif self.path == '/request_delegation':
            result = SERVER.request_delegation(
                identifier=body.get('identifier', ''),
                delegator=body.get('delegator', '')
            )
            self._respond(result)

        elif self.path == '/verify_proof':
            result = SERVER.verify_delegation_proof(
                token=body.get('token', ''),
                proof=body.get('proof', '')
            )
            self._respond({'verified': result})

        elif self.path == '/issue_certificate':
            identifier = body.get('identifier', '')
            delegator = body.get('delegator', '')
            result = SERVER.issue_delegation_certificate(
                identifier=identifier,
                delegator=delegator,
            )
            if result:
                delegate = "cdn." + identifier
                cert_pem, key_pem = generate_decert(
                    delegator=delegator,
                    delegate=delegate,
                    domains=[delegator, identifier, delegate]
                )
                result['x509_pem'] = cert_pem.decode()
                result['x509_key'] = key_pem.decode()
                result['delegate'] = delegate
                self._respond(result)
            else:
                self._respond({'error': 'issuance failed'})

        else:
            self.send_response(404)
            self.end_headers()

    def do_GET(self):
        if self.path.startswith('/get_certificate/'):
            identifier = self.path.split('/')[-1]
            result = SERVER.get_certificate(identifier)
            self._respond(result if result else {'error': 'not found'})
        else:
            self.send_response(404)
            self.end_headers()

    def _respond(self, data):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def log_message(self, format, *args):
        print(f"[DeCerts Server] {format % args}")

if __name__ == '__main__':
    port = 8080
    print(f"Starting DeCerts HTTP server on port {port}...")
    httpd = HTTPServer(('0.0.0.0', port), DeCertsHandler)
    httpd.serve_forever()