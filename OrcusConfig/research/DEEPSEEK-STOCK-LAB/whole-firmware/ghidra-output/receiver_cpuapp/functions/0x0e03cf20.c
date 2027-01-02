
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e03cf20(void)

{
  FUN_0e03cf04();
  *(uint *)(DAT_0e03cf44 + 0x88) = *(uint *)(DAT_0e03cf44 + 0x88) & 0xff0fffff;
  FUN_0e03f70c();
  FUN_0e0408b0();
  FUN_0e03cfcc();
  FUN_0e03f78c();
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

