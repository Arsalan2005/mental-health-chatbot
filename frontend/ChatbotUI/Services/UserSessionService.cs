using Microsoft.JSInterop;
using System.Threading.Tasks;

namespace ChatbotUI.Services;

public class UserSessionService
{
    private readonly IJSRuntime _js;
    private const string Key = "mh_user_id";

    public UserSessionService(IJSRuntime js)
    {
        _js = js;
    }

    public async Task<string> GetUserIdAsync()
    {
        var existing = await _js.InvokeAsync<string>("mhSession.get", Key);
        if (!string.IsNullOrWhiteSpace(existing))
            return existing;

        var id = Guid.NewGuid().ToString("N");
        await _js.InvokeVoidAsync("mhSession.set", Key, id);
        return id;
    }
}

