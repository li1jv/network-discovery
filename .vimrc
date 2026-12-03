" ── Theme ──────────────────────────────────────────────
set background=dark
set termguicolors
colorscheme gruvbox

highlight Pmenu       guibg=#3c3836 guifg=#ebdbb2
highlight PmenuSel    guibg=#504945 guifg=#ebdbb2
highlight PmenuSbar   guibg=#3c3836
highlight PmenuThumb  guibg=#665c54

highlight DiagnosticError guifg=#fb4934
highlight DiagnosticWarn  guifg=#fabd2f
highlight DiagnosticInfo  guifg=#83a598
highlight DiagnosticHint  guifg=#8ec07c

" ── LSP ────────────────────────────────────────────────
packadd lsp

call LspAddServer([#{
    \   name: 'pylsp',
    \   filetype: ['python'],
    \   path: 'pylsp',
    \   args: []
    \ }])

" ── Editing ────────────────────────────────────────────
set expandtab
set tabstop=4
set shiftwidth=4
set softtabstop=4
set autoindent

" ── Python ─────────────────────────────────────────────
" Run the current file with pytest
command! Test execute '!' . 'pytest ' . shellescape(expand('%:p'))
