package com.example.kb.api;

import com.example.kb.application.ImportSummary;
import com.example.kb.application.ImportUseCase;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;

@RestController
@RequestMapping("/api/knowledge")
@CrossOrigin(origins = "*")
public class ImportController {

    private final ImportUseCase importUseCase;

    public ImportController(ImportUseCase importUseCase) {
        this.importUseCase = importUseCase;
    }

    @PostMapping("/import")
    public Result<ImportSummary> importJsonl(@RequestParam("file") MultipartFile file) throws IOException {
        return Result.ok(importUseCase.importJsonl(file.getInputStream()));
    }
}
