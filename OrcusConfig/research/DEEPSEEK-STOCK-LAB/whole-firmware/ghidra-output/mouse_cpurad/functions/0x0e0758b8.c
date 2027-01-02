
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e0758b8(void)

{
  FUN_0e075884();
  *(uint *)(DAT_0e0758dc + 0x88) = *(uint *)(DAT_0e0758dc + 0x88) & 0xff0fffff;
  FUN_0e07d174();
  FUN_0e07e5d8();
  FUN_0e075964();
  FUN_0e07d210();
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

