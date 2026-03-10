package cn.pack;

import org.apache.tika.Tika;
import org.apache.tika.exception.TikaException;
import org.apache.tika.metadata.Metadata;
import org.apache.tika.parser.ParseContext;
import org.apache.tika.parser.pdf.PDFParser;
import org.apache.tika.sax.BodyContentHandler;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.xml.sax.SAXException;

import java.io.IOException;

@RestController
@RequestMapping("/api")
public class TikaController {

    private final Tika tika = new Tika();

    @GetMapping("/version")
    public String getTikaVersion() {
        // Get Tika version from Maven properties or return configured version
        String tikaVersion = getClass().getPackage().getImplementationVersion();
        if (tikaVersion == null) {
            tikaVersion = "3.2.1"; // Fallback to known version from pom.xml
        }
        return "Apache Tika version: " + tikaVersion + " (configured: 3.2.1)";
    }

    @PostMapping("/extract-text")
    public String extractText(@RequestParam("file") MultipartFile file) {
        try {
            String content = tika.parseToString(file.getInputStream());
            return content;
        } catch (IOException | TikaException e) {
            return "Error processing file: " + e.getMessage();
        }
    }

    @PostMapping("/detect-type")
    public String detectFileType(@RequestParam("file") MultipartFile file) {
        try {
            String mimeType = tika.detect(file.getInputStream());
            return "Detected MIME type: " + mimeType;
        } catch (IOException e) {
            return "Error detecting file type: " + e.getMessage();
        }
    }

    @PostMapping("/extract-pdf")
    public String extractPdfText(@RequestParam("file") MultipartFile file) {
        try {
            // Check if the file is a PDF
            String mimeType = tika.detect(file.getInputStream());
            if (!mimeType.equals("application/pdf")) {
                return "Error: File is not a PDF. Detected type: " + mimeType;
            }

            // Use PDFParser specifically for PDF extraction
            PDFParser pdfParser = new PDFParser();
            BodyContentHandler handler = new BodyContentHandler(-1); // No limit on content length
            Metadata metadata = new Metadata();
            ParseContext parseContext = new ParseContext();
            
            // Reset the input stream since we used it for detection
            pdfParser.parse(file.getInputStream(), handler, metadata, parseContext);
            
            String content = handler.toString();
            
            // Add some metadata information
            StringBuilder result = new StringBuilder();
            result.append("=== PDF Content Extracted using PDFParser ===\n");
            result.append("Title: ").append(metadata.get("title") != null ? metadata.get("title") : "N/A").append("\n");
            result.append("Author: ").append(metadata.get("Author") != null ? metadata.get("Author") : "N/A").append("\n");
            result.append("Pages: ").append(metadata.get("xmpTPg:NPages") != null ? metadata.get("xmpTPg:NPages") : "N/A").append("\n");
            result.append("\n=== Content ===\n");
            result.append(content);
            
            return result.toString();
            
        } catch (IOException | TikaException | SAXException e) {
            return "Error processing PDF file: " + e.getMessage();
        }
    }
}
