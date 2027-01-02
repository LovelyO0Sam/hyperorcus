
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e044c1e(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  int unaff_r5;
  undefined1 unaff_r6;
  
  *(undefined1 *)(unaff_r5 + 0x15) = unaff_r6;
  *(undefined4 *)(unaff_r5 + 0x60) = param_3;
  *(char *)(*(int *)(unaff_r5 + 0x74) + 0x11) = (char)unaff_r5;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

