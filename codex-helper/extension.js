// extension.js
const vscode = require('vscode');

async function ensureApiKey(context) {
  let key = await context.secrets.get('openai_api_key');
  if (!key) {
    key = await vscode.window.showInputBox({
      prompt: 'Enter your OpenAI API key (saved securely in VS Code)',
      password: true,
      ignoreFocusOut: true
    });
    if (key) await context.secrets.store('openai_api_key', key); // <-- store entered key, no hardcoding
  }
  return key;
}

async function callOpenAI(apiKey, prompt) {
  const res = await fetch('https://api.openai.com/v1/responses', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${apiKey}`
    },
    body: JSON.stringify({
      model: 'gpt-4o-mini',
      input: prompt
    })
  });

  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  const data = await res.json();

  let text = '';
  for (const item of data.output || []) {
    for (const part of item.content || []) {
      if (part.type === 'output_text') text += part.text;
    }
  }
  return (text || 'No text output received from Codex.').trim();
}

function activate(context) {
  const askCmd = vscode.commands.registerCommand('codex-helper.askCodex', async () => {
    const editor = vscode.window.activeTextEditor;
    let selected = editor?.document.getText(editor.selection);

    if (!selected) {
      selected = await vscode.window.showInputBox({
        prompt: 'Ask Codex (type a question or instruction)',
        ignoreFocusOut: true
      });
    }
    if (!selected) return;

    const apiKey = await ensureApiKey(context);
    if (!apiKey) {
      vscode.window.showErrorMessage('OpenAI API key not provided.');
      return;
    }

    vscode.window.setStatusBarMessage('$(rocket) Sending to Codex…', 2000);
    try {
      const reply = await callOpenAI(apiKey, selected);
      const doc = await vscode.workspace.openTextDocument({ content: reply, language: 'markdown' });
      vscode.window.showTextDocument(doc, { preview: false });
    } catch (err) {
      vscode.window.showErrorMessage('Codex Error: ' + err.message);
    }
  });

  const resetCmd = vscode.commands.registerCommand('codex-helper.resetApiKey', async () => {
    await context.secrets.delete('openai_api_key');
    vscode.window.showInformationMessage('OpenAI API key removed. It will be requested next time.');
  });

  context.subscriptions.push(askCmd, resetCmd);
}

function deactivate() {}
module.exports = { activate, deactivate };
