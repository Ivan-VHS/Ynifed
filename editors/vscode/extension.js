'use strict';

const vscode = require('vscode');
const { LanguageClient, TransportKind } = require('vscode-languageclient/node');

let client;

function activate(context) {
    const configuration = vscode.workspace.getConfiguration('ynifed');
    const pythonPath = configuration.get('pythonPath', 'python');
    const databasePath = configuration.get('databasePath', 'ynifed.db');

    const serverOptions = {
        command: pythonPath,
        args: ['-m', 'ynifed', 'lsp', '--db', databasePath],
        transport: TransportKind.stdio
    };

    const clientOptions = {
        documentSelector: [{ scheme: 'file' }],
        outputChannelName: 'Ynifed Context'
    };

    client = new LanguageClient(
        'ynifedContext',
        'Ynifed Context',
        serverOptions,
        clientOptions
    );
    context.subscriptions.push(client.start());
}

async function deactivate() {
    if (client) {
        await client.stop();
        client = undefined;
    }
}

module.exports = { activate, deactivate };
