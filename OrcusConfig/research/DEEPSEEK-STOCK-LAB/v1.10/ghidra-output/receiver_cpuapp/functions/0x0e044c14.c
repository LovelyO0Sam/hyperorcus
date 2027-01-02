
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e044c14(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined1 uVar1;
  int unaff_r5;
  int unaff_r6;
  undefined1 unaff_r7;
  
  uVar1 = *(undefined1 *)(unaff_r6 + 5);
  *(undefined1 *)(unaff_r6 + 0x1d) = uVar1;
  *(undefined1 *)(unaff_r5 + 9) = unaff_r7;
  *(undefined1 *)(unaff_r5 + 5) = uVar1;
  *(char *)(unaff_r5 + 0x15) = (char)unaff_r6;
  *(undefined4 *)(unaff_r5 + 0x60) = param_3;
  *(char *)(*(int *)(unaff_r5 + 0x74) + 0x11) = (char)unaff_r5;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

