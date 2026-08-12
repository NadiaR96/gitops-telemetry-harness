package main

import (
	"bytes"
	"io"
	"os"
	"strings"
	"testing"
)

func TestTelemetryScannerOutputFormat(t *testing.T) {
	// 1. Intercept the standard error stream buffer to capture the binary's output
	oldStderr := os.Stderr
	r, w, _ := os.Pipe()
	os.Stderr = w

	// 2. Execute your real production logging system function
	outputLog("FAIL", "VALIDATOR", "Detected cross-provider dependency trap", "main.tf")

	// 3. Close the stream writer and restore the original OS pointer configurations
	w.Close()
	os.Stderr = oldStderr

	// 4. Read the captured string block from the read pipe
	var buf bytes.Buffer
	io.Copy(&buf, r)
	resultLog := buf.String()

	// 5. Run your assertions against the output data rows
	if !strings.Contains(resultLog, `"level":"FAIL"`) {
		t.Errorf("Expected telemetry payload level mapping to be preserved. Got: %s", resultLog)
	}
	if !strings.Contains(resultLog, `"target_file":"main.tf"`) {
		t.Errorf("Expected target filename token extraction validation to match. Got: %s", resultLog)
	}
}
