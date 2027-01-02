
int FUN_0e07a244(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  code *pcVar1;
  int iVar2;
  int *piVar3;
  uint uVar4;
  undefined4 unaff_r4;
  int iVar5;
  undefined4 unaff_r5;
  uint *puVar6;
  
  FUN_0e075828(0x1c6,1,0);
  FUN_0e0757e4(0x1c6);
  iVar5 = *(int *)(param_1 + 4);
  FUN_0e084ce2(*(undefined4 *)(iVar5 + 0xc),1);
  iVar2 = **(int **)(param_1 + 4);
  *(undefined4 *)(iVar2 + 0x524) = *(undefined4 *)(iVar5 + 0x14);
  *(uint *)(iVar2 + 0x56c) =
       (uint)(ushort)(*(ushort *)(iVar5 + 0x1c) | *(ushort *)(iVar5 + 0x1e) |
                      *(ushort *)(iVar5 + 0x20) | *(ushort *)(iVar5 + 0x22)) |
       (uint)(byte)(*(byte *)(iVar5 + 0x19) | *(byte *)(iVar5 + 0x1a) | *(byte *)(iVar5 + 0x18));
  piVar3 = *(int **)(param_1 + 4);
  iVar2 = *piVar3;
  *(undefined4 *)(iVar2 + 0x500) = 8;
  *(int *)(iVar2 + 0x73c) = piVar3[9];
  *(undefined4 *)(iVar2 + 0x740) = 0;
  *(undefined4 *)(iVar2 + 0x50) = 1;
  do {
  } while (*(int *)(iVar2 + 0x168) == 0);
  *(undefined4 *)(iVar2 + 0x168) = 0;
  *(undefined4 *)(iVar2 + 0x54) = 1;
  *(undefined4 *)(iVar2 + 0x304) = 0x4000000;
  do {
  } while (*(int *)(iVar2 + 0x130) == 0);
  *(undefined4 *)(iVar2 + 0x500) = 0;
  pcVar1 = DAT_0e07a2e0;
  puVar6 = *(uint **)(param_1 + 0x24);
  if (puVar6 != (uint *)0x0) {
    param_4 = 3;
    *(undefined1 *)(puVar6 + 1) = 3;
  }
  iVar2 = FUN_0e0811ee(param_1,pcVar1,0,param_4,unaff_r4,unaff_r5);
  if (iVar2 != 0) {
    iVar2 = (*pcVar1)(param_1,3);
    if ((iVar2 < 0) && (iVar2 != -0x86)) {
      return iVar2;
    }
    if (puVar6 == (uint *)0x0) {
      iVar2 = (*pcVar1)(param_1);
      return iVar2;
    }
    *(undefined1 *)(puVar6 + 1) = 1;
    uVar4 = *puVar6;
    if (-1 < (int)(uVar4 << 0x18)) {
      iVar2 = (*pcVar1)(param_1);
      *(char *)(puVar6 + 1) = (char)((uVar4 & 0xff) >> 7);
      return iVar2;
    }
  }
  return 0;
}

