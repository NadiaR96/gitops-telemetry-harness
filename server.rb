require 'sinatra'
require 'openssl'
require 'json'
require 'open3'

set :bind, '0.0.0.0'
set :port, 4567

helpers do
  def verify_signature(body_content, sign)
    halt 401, "Missing signature" if sign.nil? || sign.empty?

    key = ENV.fetch('GITHUB_WEBHOOK_SECRET', 'development_secret_token')
    expected = 'sha256=' + OpenSSL::HMAC.hexdigest(OpenSSL::Digest.new('sha256'), key, body_content)

    unless sign.bytesize == expected.bytesize && Rack::Utils.secure_compare(expected, sign)
      halt 401, "Signatures do not match"
    end
  end
end

post '/payload' do
  payload_body = request.body.read
  verify_signature(payload_body, request.env['HTTP_X_HUB_SIGNATURE_256'])

  begin
    data = JSON.parse(payload_body)
  rescue JSON::ParserError
    halt 400, "Invalid JSON payload"
  end

  return 200 unless data['ref'] == 'refs/heads/main'

  clone_url = data.dig('repository', 'clone_url').to_s
  halt 400, "Invalid repository clone_url" unless clone_url.match?(%r{\Ahttps://github\.com/[\w.-]+/[\w.-]+(\.git)?\z})

  Thread.new do
    puts "[ENGINE] Launching infrastructure validation harness..."
    # Argument list prevents shell command injection
    _stdout, stderr, status = Open3.capture3("./verify_harness_binary", "--repo=#{clone_url}")

    if status.exitstatus != 0
      puts "[AI GATEWAY] Validation failure detected. Ingesting errors to Google GenAI..."
      pid = spawn("./.venv/bin/python3", "trigger_agent_graph.py", "--errors", stderr.strip)
      Process.detach(pid)
    end
  end

  status 202
end
