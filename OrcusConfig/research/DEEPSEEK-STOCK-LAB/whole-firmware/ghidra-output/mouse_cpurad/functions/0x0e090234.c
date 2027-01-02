
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e090234(void)

{
  int unaff_r7;
  
  *(int *)(unaff_r7 + 0x4c) = unaff_r7;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

