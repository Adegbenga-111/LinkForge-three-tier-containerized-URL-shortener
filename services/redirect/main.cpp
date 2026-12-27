#include <cstdlib>
#include <iostream>
#include <string>
#include <curl/curl.h>
#include <crow.h>
#include <nlohmann/json.hpp>

using json = nlohmann::json;

static size_t write_callback(void* contents, size_t size, size_t nmemb, void* userp) {
    const size_t total = size * nmemb;
    static_cast<std::string*>(userp)->append(static_cast<char*>(contents), total);
    return total;
}

std::string api_base() {
    const char* value = std::getenv("API_BASE_URL");
    return value ? value : "http://localhost:8000";
}

int main() {
    curl_global_init(CURL_GLOBAL_DEFAULT);
    crow::SimpleApp app;

    CROW_ROUTE(app, "/health")([] {
        return crow::response(200, "redirect service healthy");
    });

    CROW_ROUTE(app, "/<string>")([](const std::string& code) {
        if (code.empty() || code.size() > 16) return crow::response(400, "Invalid short code");
        for (char c : code) {
            if (!std::isalnum(static_cast<unsigned char>(c))) return crow::response(400, "Invalid short code");
        }

        CURL* curl = curl_easy_init();
        if (!curl) return crow::response(500, "HTTP client initialization failed");

        std::string response_body;
        const std::string url = api_base() + "/api/urls/" + code;
        curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
        curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, write_callback);
        curl_easy_setopt(curl, CURLOPT_WRITEDATA, &response_body);
        curl_easy_setopt(curl, CURLOPT_TIMEOUT, 20L);
        curl_easy_setopt(curl, CURLOPT_FOLLOWLOCATION, 0L);

        char curl_error[CURL_ERROR_SIZE] = {};
curl_easy_setopt(curl, CURLOPT_ERRORBUFFER, curl_error);

const CURLcode result = curl_easy_perform(curl);
long status = 0;
curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &status);

if (result != CURLE_OK) {
    std::cerr << "URL API request failed: "
              << curl_easy_strerror(result)
              << " | Details: " << curl_error
              << " | URL: " << url << std::endl;
    curl_easy_cleanup(curl);
    return crow::response(502, "URL API unavailable");
}

if (status != 200) {
    std::cerr << "URL API returned HTTP " << status
              << " | Body: " << response_body << std::endl;
}

curl_easy_cleanup(curl);
        if (status == 404) return crow::response(404, "Short link not found");
        if (status != 200) return crow::response(502, "Could not resolve short link");

        try {
            const auto data = json::parse(response_body);
            const std::string destination = data.at("original_url").get<std::string>();

            // Record the click through the API. A tracking failure should not
            // prevent a valid redirect from working.
            CURL* event_curl = curl_easy_init();
            if (event_curl) {
                std::string event_response;
                const std::string event_url = api_base() + "/api/events/click";
                const std::string payload = json{
                    {"code", code},
                    {"user_agent", "redirect-service"}
                }.dump();
                struct curl_slist* headers = nullptr;
                headers = curl_slist_append(headers, "Content-Type: application/json");
                curl_easy_setopt(event_curl, CURLOPT_URL, event_url.c_str());
                curl_easy_setopt(event_curl, CURLOPT_HTTPHEADER, headers);
                curl_easy_setopt(event_curl, CURLOPT_POSTFIELDS, payload.c_str());
                curl_easy_setopt(event_curl, CURLOPT_WRITEFUNCTION, write_callback);
                curl_easy_setopt(event_curl, CURLOPT_WRITEDATA, &event_response);
                curl_easy_setopt(event_curl, CURLOPT_TIMEOUT, 2L);
                curl_easy_perform(event_curl);
                curl_slist_free_all(headers);
                curl_easy_cleanup(event_curl);
            }

            crow::response redirect(302);
            redirect.add_header("Location", destination);
            return redirect;
        } catch (...) {
            return crow::response(502, "Invalid response from URL API");
        }
    });

    const char* port_env = std::getenv("PORT");
    const int port = port_env ? std::stoi(port_env) : 8081;
    app.port(port).multithreaded().run();
    curl_global_cleanup();
}
