.text
.globl ynifed_find_byte_x86_64
.type ynifed_find_byte_x86_64,@function
ynifed_find_byte_x86_64:
    testq %rdi, %rdi
    je .Lnone_ynifed
    testq %rsi, %rsi
    je .Lnone_ynifed
    movq %rdi, %r8
    movq %rsi, %rcx
    movzbl %dl, %eax
    repne scasb
    jne .Lnone_ynifed
    leaq -1(%rdi), %rax
    subq %r8, %rax
    ret
.Lnone_ynifed:
    movq $-1, %rax
    ret
.size ynifed_find_byte_x86_64, .-ynifed_find_byte_x86_64
.section .note.GNU-stack,"",@progbits
