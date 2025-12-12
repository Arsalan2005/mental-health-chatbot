using Microsoft.AspNetCore.Components.Web;
using Microsoft.AspNetCore.Components.WebAssembly.Hosting;
using ChatbotUI;
using ChatbotUI.Services;

var builder = WebAssemblyHostBuilder.CreateDefault(args);
builder.RootComponents.Add<App>("#app");
builder.RootComponents.Add<HeadOutlet>("head::after");

// API base selection based on UI scheme (http/https)
var apiBaseHttp = builder.Configuration["Api:BaseHttp"] ?? "http://localhost:8000";
var apiBaseHttps = builder.Configuration["Api:BaseHttps"] ?? "https://localhost:8001";
var isHttpsUi = builder.HostEnvironment.BaseAddress.StartsWith("https", StringComparison.OrdinalIgnoreCase);
var apiBase = isHttpsUi ? apiBaseHttps : apiBaseHttp;

// HttpClient for calling Python API
builder.Services.AddScoped(sp => new HttpClient { BaseAddress = new Uri(apiBase) });

// Register Mental Health Chat Service
builder.Services.AddScoped<MentalHealthChatService>();
builder.Services.AddScoped<UserSessionService>();
builder.Services.AddScoped<AppConfigService>();

await builder.Build().RunAsync();
