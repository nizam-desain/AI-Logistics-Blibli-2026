package com.blibli.logistics_api;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

@RestController
public class LogisticsController {

    private final String PYTHON_URL = "http://127.0.0.1:5000/ai";

    @GetMapping("/api/cek-prediksi")
    public String panggilAI() {
        return new RestTemplate().getForObject(PYTHON_URL + "/predict-delay", String.class);
    }

    @GetMapping("/api/cek-visi")
    public String panggilVisi() {
        return new RestTemplate().getForObject(PYTHON_URL + "/vision-analysis", String.class);
    }

    @GetMapping("/api/optimasi-rute")
    public String optimasiRute() {
        return new RestTemplate().getForObject(PYTHON_URL + "/optimize-route", String.class);
    }
}