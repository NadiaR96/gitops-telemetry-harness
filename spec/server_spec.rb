require 'rspec'
require_relative '../server'

RSpec.describe 'GitOps Ingress Gateway Cryptographic Boundary' do
  # In classic Sinatra, helpers are mixed straight into Sinatra::Application instances
  let(:app_instance) { Sinatra::Application.allocate }

  before do
    # Intercept Sinatra's internal halt signal to track security rejections natively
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

  it 'natively identifies the local development token string and permits ingress access' do
    body_content = { ref: 'refs/heads/main' }.to_json
    dev_signature = 'sha256=development_secret_token'

    expect {
      app_instance.verify_signature(body_content, dev_signature)
    }.not_to raise_error
  end
end
