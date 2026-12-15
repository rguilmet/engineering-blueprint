export interface DeviceHealthSnapshot {
  deviceId: string;
  app: string;
  fwVersion: string;
  tsUtc: string;
  dramFreeBytes: number;
  dramLargestBytes: number;
  i2c0Errors: number;
  sdOk: boolean;
}

export interface TelemetryEnvelope {
  source: string;
  cachedAtUtc: string;
  ttlSeconds: number;
  items: DeviceHealthSnapshot[];
}

export interface ProxyErrorResponse {
  error: string;
  code: number;
}
