
void FUN_0e07c0fc(int *param_1,int *param_2,int param_3)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  
  iVar2 = FUN_0e0852e2();
  if (iVar2 == 0xf) {
    bVar1 = *(byte *)(param_3 + 10);
  }
  else {
    bVar1 = *(byte *)(param_3 + 0xb);
  }
  uVar4 = (uint)bVar1;
  iVar2 = FUN_0e0852e2(param_2);
  if (iVar2 == 0xf) {
    bVar1 = *(byte *)(param_3 + 10);
  }
  else {
    bVar1 = *(byte *)(param_3 + 0xb);
  }
  uVar5 = (uint)bVar1;
  iVar3 = FUN_0e07c0ec(param_1[1],uVar4);
  iVar2 = DAT_0e07c17c;
  if ((iVar3 == DAT_0e07c17c) && (iVar3 = FUN_0e07c0ec(param_2[1],uVar5), iVar3 == iVar2)) {
    *(uint *)(*param_1 + 0x200) = *(uint *)(*param_1 + 0x200) & ~(1 << uVar4);
    *(uint *)(*param_2 + 0x200) = *(uint *)(*param_2 + 0x200) & ~(1 << uVar5);
    *(undefined4 *)(*param_1 + (uVar4 & 0x3f) * 4 + 0x80) = 0;
    *(undefined4 *)(*param_2 + uVar5 * 4 + 0x180) = 0;
  }
  return;
}

