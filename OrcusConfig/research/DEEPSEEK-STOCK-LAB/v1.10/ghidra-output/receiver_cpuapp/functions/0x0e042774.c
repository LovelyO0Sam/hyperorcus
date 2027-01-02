
undefined4 FUN_0e042774(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int *piVar2;
  int iVar3;
  
  FUN_0e03ced8(0x1d5,1,0,param_4,param_4);
  FUN_0e03cebc(0x1d5);
  iVar3 = *(int *)(param_1 + 4);
  FUN_0e042756(*(undefined4 *)(iVar3 + 0xc),1);
  iVar1 = **(int **)(param_1 + 4);
  *(undefined4 *)(iVar1 + 0x524) = *(undefined4 *)(iVar3 + 0x18);
  *(uint *)(iVar1 + 0x56c) =
       (uint)(ushort)(*(ushort *)(iVar3 + 0x20) | *(ushort *)(iVar3 + 0x22) |
                      *(ushort *)(iVar3 + 0x24) | *(ushort *)(iVar3 + 0x26)) |
       (uint)(byte)(*(byte *)(iVar3 + 0x1d) | *(byte *)(iVar3 + 0x1e) | *(byte *)(iVar3 + 0x1c));
  piVar2 = *(int **)(param_1 + 4);
  iVar1 = *piVar2;
  *(uint *)(iVar1 + 0x200) = *(uint *)(iVar1 + 0x200) | 0x40000;
  *(undefined4 *)(iVar1 + 0x500) = 8;
  *(int *)(iVar1 + 0x73c) = piVar2[10];
  *(undefined4 *)(iVar1 + 0x740) = 0;
  *(undefined4 *)(iVar1 + 0x50) = 1;
  do {
  } while (*(int *)(iVar1 + 0x130) == 0);
  *(undefined4 *)(iVar1 + 0x500) = 0;
  FUN_0e042756(*(undefined4 *)(*(int *)(param_1 + 4) + 0xc),0);
  piVar2 = *(int **)(param_1 + 4);
  iVar1 = *piVar2;
  FUN_0e042756(piVar2[3],0);
  *(undefined4 *)(iVar1 + 0x500) = 8;
  if ((char)piVar2[2] == '\0') {
    *(int *)(iVar1 + 0x704) = piVar2[0xb];
    *(undefined4 *)(iVar1 + 0x708) = 1;
    *(undefined4 *)(iVar1 + 0x14c) = 0;
    *(undefined4 *)(iVar1 + 0x28) = 1;
  }
  return 0;
}

