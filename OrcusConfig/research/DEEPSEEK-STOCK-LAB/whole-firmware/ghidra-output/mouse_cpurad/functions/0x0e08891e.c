
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08891e(void)

{
  byte bVar1;
  ushort uVar2;
  undefined1 uVar3;
  uint uVar4;
  byte *unaff_r4;
  int iVar5;
  int unaff_r8;
  
  uVar4 = DAT_0e088b50;
  bVar1 = *unaff_r4;
  iVar5 = *(int *)(iRam0e088a40 + 8);
  *(char *)(iVar5 + 0x11) = (char)DAT_0e088b50;
  *(uint *)(unaff_r4 + 0x68) = (uint)bVar1;
  uVar3 = (undefined1)(uVar4 >> 0x18);
  *(undefined1 *)(unaff_r8 * 0x100 + 8) = uVar3;
  uVar2 = *(ushort *)(iVar5 + 0x34);
  *(undefined1 *)(uVar4 + 9) = 0x40;
  *(undefined1 *)((uVar4 >> 0x18) + 10) = uVar3;
  *(undefined1 *)(uVar2 + 10) = 0x98;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

