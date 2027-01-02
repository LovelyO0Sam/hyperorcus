
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e0758e0(void)

{
  FUN_0e0758ac();
  *(uint *)(DAT_0e075904 + 0x88) = *(uint *)(DAT_0e075904 + 0x88) & 0xff0fffff;
  FUN_0e07d1ac();
  FUN_0e07e610();
  FUN_0e07598c();
  FUN_0e07d248();
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

