require 'sinatra'
require 'openssl'
require 'json'
require 'open3'

set :bind, '0.0.0.0'
set :port, 4567

helpers do
  def verify_signature(payload, sign)
    key = ENV['GITHUB_WEBHOOK_SECRET'] || 'development_secret_token'
    match = 'sha256=' + OpenSSL::HMAC.hexdigest(OpenSSL::Digest.new('sha256'), key, payload)
    halt 401, "Signatures do not match" unless Rack::Utils.secure_compare(match, sign)
  end
end

post '/payload' do
  request.body.rewind
  payload_body = request.body.read
  verify_signature(payload_body, request.env['HTTP_X_HUB_SIGNATURE_256'])
  
  data = JSON.parse(payload_body)
  return 200 unless data['ref'] == 'refs/heads/main'

  Thread.new do
    puts "[ENGINE] Launching infrastructure validation harness..."
    stdout, stderr, status = Open3.capture3("./verify_harness_binary --repo=#{data['repository']['clone_url']}")
    
    if status.exitstatus != 0
      puts "[AI GATEWAY] Validation failure detected. Ingesting errors to Google ADK..."
    end
  end

  status 202
end
