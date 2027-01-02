
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e088994(undefined4 param_1,uint param_2)

{
  ushort uVar1;
  undefined1 uVar2;
  int unaff_r4;
  undefined4 unaff_r5;
  int iVar3;
  int unaff_r8;
  
  iVar3 = *(int *)(iRam0e088a40 + 8);
  *(char *)(iVar3 + 0x11) = (char)param_2;
  *(undefined4 *)(unaff_r4 + 0x68) = unaff_r5;
  *(undefined1 *)(unaff_r8 * 0x100 + 8) = uVar2;
  uVar1 = *(ushort *)(iVar3 + 0x34);
  *(undefined1 *)(param_2 + 9) = 0x40;
  uVar2 = (undefined1)(param_2 >> 0x18);
  *(undefined1 *)((param_2 >> 0x18) + 10) = uVar2;
  *(undefined1 *)(uVar1 + 10) = 0x98;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

