require 'rspec'
require 'openssl'
require_relative '../server'

RSpec.describe 'GitOps Ingress Gateway Cryptographic Boundary' do
  let(:app_instance) { Sinatra::Application.allocate }

  before do
    allow(app_instance).to receive(:halt) do |status, message|
      raise "HaltCalled:#{status}:#{message}"
    end
  end

  it 'securely catches a cryptographic signature mismatch and triggers a 401 drop' do
    body_content = { ref: 'refs/heads/main' }.to_json
    bad_signature = 'sha256=completely_corrupted_token_string'

    expect {
      app_instance.verify_signature(body_content, bad_signature)
    }.to raise_error(RuntimeError, /HaltCalled:401:Signatures do not match/)
  end

  it 'rejects missing or empty signature headers with 401' do
    body_content = { ref: 'refs/heads/main' }.to_json

    expect {
      app_instance.verify_signature(body_content, nil)
    }.to raise_error(RuntimeError, /HaltCalled:401:Missing signature/)
  end

  it 'validates a genuine HMAC-SHA256 signature in constant time and permits ingress' do
    body_content = { ref: 'refs/heads/main' }.to_json
    key = ENV.fetch('GITHUB_WEBHOOK_SECRET', 'development_secret_token')
    valid_signature = 'sha256=' + OpenSSL::HMAC.hexdigest(OpenSSL::Digest.new('sha256'), key, body_content)

    expect {
      app_instance.verify_signature(body_content, valid_signature)
    }.not_to raise_error
  end
end
