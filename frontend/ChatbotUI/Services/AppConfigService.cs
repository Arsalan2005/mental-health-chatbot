using Microsoft.AspNetCore.Components;
using Microsoft.Extensions.Configuration;

namespace ChatbotUI.Services;

public class AppConfigService
{
    private readonly IConfiguration _cfg;
    private readonly NavigationManager _nav;

    public AppConfigService(IConfiguration cfg, NavigationManager nav)
    {
        _cfg = cfg;
        _nav = nav;
    }

    public string ApiBaseHttp => _cfg["Api:BaseHttp"] ?? "http://localhost:8000";
    public string ApiBaseHttps => _cfg["Api:BaseHttps"] ?? "http://localhost:8000";
    public string WsPath => _cfg["Api:WsPath"] ?? "/ws";

    public bool IsHttpsUi => new Uri(_nav.Uri).Scheme == Uri.UriSchemeHttps;
    public string ApiBase => IsHttpsUi ? ApiBaseHttps : ApiBaseHttp;
    public Uri ApiBaseUri => new Uri(ApiBase);

    public string BuildWsUrl(string clientId)
    {
        var baseUri = ApiBaseUri;
        var scheme = baseUri.Scheme == Uri.UriSchemeHttps ? "wss" : "ws";
        var builder = new UriBuilder(baseUri)
        {
            Scheme = scheme,
            Host = baseUri.Host,
            Port = baseUri.IsDefaultPort ? (scheme == "wss" ? 443 : 80) : baseUri.Port,
            Path = $"{WsPath.TrimEnd('/')}/{clientId}"
        };
        return builder.Uri.ToString();
    }
}
