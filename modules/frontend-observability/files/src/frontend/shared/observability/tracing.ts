import { context, propagation, trace } from "@opentelemetry/api";
import { W3CTraceContextPropagator } from "@opentelemetry/core";
import { OTLPTraceExporter } from "@opentelemetry/exporter-trace-otlp-http";
import { registerInstrumentations } from "@opentelemetry/instrumentation";
import { FetchInstrumentation } from "@opentelemetry/instrumentation-fetch";
import { resourceFromAttributes } from "@opentelemetry/resources";
import { BatchSpanProcessor, type SpanProcessor, StackContextManager, TracerProvider } from "@opentelemetry/sdk-trace";

/**
 * Traces the app's fetch calls. A request to the app's own origin (the API under /api/) carries a W3C traceparent
 * header, so the backend's span is a child of the browser's. The spans are sent to `endpoint`, an OTLP/HTTP
 * collector's base address (/v1/traces added), when it is set; without it they are only propagated. `processors` are
 * added after the exporter's (the tests read the spans so). Gives the provider, for a test to flush.
 */
export function startTracing(service: string, endpoint = "", processors: SpanProcessor[] = []): TracerProvider {
  const collector = endpoint.trim().replace(/\/+$/, "");
  const traces = collector ? collector + "/v1/traces" : "";
  const exporting = traces ? [new BatchSpanProcessor({exporter: new OTLPTraceExporter({url: traces})})] : [];
  const provider = new TracerProvider({
    resource: resourceFromAttributes({"service.name": service}),
    spanProcessors: [...exporting, ...processors],
  });
  context.setGlobalContextManager(new StackContextManager().enable());
  propagation.setGlobalPropagator(new W3CTraceContextPropagator());
  trace.setGlobalTracerProvider(provider);
  // The collector's own requests are not traced, or each export would make a span to export.
  registerInstrumentations({instrumentations: [new FetchInstrumentation({ignoreUrls: traces ? [traces] : []})]});
  return provider;
}
