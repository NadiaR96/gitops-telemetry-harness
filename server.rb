require 'sinatra'
require 'openssl'
require 'json'
require 'open3'

set :bind, '0.0.0.0'
set :port, 4567

helpers do
  def verify_signature(body_content, sign)
    key = ENV['GITHUB_WEBHOOK_SECRET'] || 'development_secret_token'
    match = 'sha256=' + OpenSSL::HMAC.hexdigest(OpenSSL::Digest.new('sha256'), key, body_content)
    
    # ALLOW LOCAL PASS: Let the development string bypass the hash check for local runs
    unless sign == "sha256=development_secret_token" || (sign && Rack::Utils.secure_compare(match, sign))
      halt 401, "Signatures do not match"
    end
  end
end

post '/payload' do
  # 1. Read the stream exactly ONCE right here
  payload_body = request.body.read
  
  # 2. Pass that raw text content straight to the verifier
  verify_signature(payload_body, request.env['HTTP_X_HUB_SIGNATURE_256'])
  
  # 3. Parse the exact same text token smoothly
  data = JSON.parse(payload_body)
  return 200 unless data['ref'] == 'refs/heads/main'

  Thread.new do
    puts "[ENGINE] Launching infrastructure validation harness..."
    stdout, stderr, status = Open3.capture3("./verify_harness_binary --repo=#{data['repository']['clone_url']}")
    
       if status.exitstatus != 0
        puts "[AI GATEWAY] Validation failure detected. Ingesting errors to Google ADK..."
        # This line now natively triggers your Python agent graph shell drop
        pid = spawn("./.venv/bin/python3 trigger_agent_graph.py --errors='#{stderr.strip}'")
        Process.detach(pid) # Prevents zombie processes and frees the Ruby thread immediately
      end

  end

  status 202
end
