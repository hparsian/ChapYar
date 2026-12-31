package io.github.hparsian.chapyar;

final class ShareType {
 static boolean accepts(String type) {
  // Mixed batches may arrive as */* even with specific manifest filters.
  // The importer still has to decode each image or parse each PDF.
  return type != null && (type.startsWith("image/") || type.equals("application/pdf")
      || type.equals("application/octet-stream") || type.equals("*/*"));
 }
}
