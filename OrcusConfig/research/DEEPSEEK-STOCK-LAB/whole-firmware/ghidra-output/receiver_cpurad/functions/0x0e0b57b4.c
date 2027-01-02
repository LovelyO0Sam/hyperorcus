
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e0b57b4(void)

{
  FUN_0e0b5780();
  *(uint *)(DAT_0e0b57d8 + 0x88) = *(uint *)(DAT_0e0b57d8 + 0x88) & 0xff0fffff;
  FUN_0e0bb150();
  FUN_0e0bc568();
  FUN_0e0b5860();
  FUN_0e0bb1d8();
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

