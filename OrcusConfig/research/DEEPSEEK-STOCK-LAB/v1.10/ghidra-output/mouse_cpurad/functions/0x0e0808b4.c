
int FUN_0e0808b4(int *param_1,undefined4 param_2,uint param_3)

{
  int iVar1;
  undefined4 extraout_r2;
  uint uVar2;
  int iVar3;
  undefined8 uVar4;
  
  iVar3 = *param_1;
  if ((param_3 != 0) && (param_3 >> 3 < *(uint *)(iVar3 + 8))) {
    uVar2 = param_3 + 0xb >> 3;
    iVar1 = FUN_0e080714(iVar3,uVar2);
    if (iVar1 != 0) {
      uVar4 = FUN_0e080668(iVar3,iVar1);
      if (uVar2 < (uint)uVar4) {
        FUN_0e0807ae(iVar3,(int)((ulonglong)uVar4 >> 0x20),iVar1 + uVar2);
        FUN_0e080672(iVar3,extraout_r2);
      }
      iVar3 = iVar3 + iVar1 * 8;
      *(ushort *)(iVar3 + 2) = *(ushort *)(iVar3 + 2) | 1;
      return iVar3 + 4;
    }
  }
  return 0;
}

