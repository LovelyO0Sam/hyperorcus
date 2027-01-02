
undefined1 * FUN_0e06dce8(void)

{
  byte bVar1;
  byte bVar2;
  byte *pbVar3;
  int iVar4;
  undefined1 uStack00000000;
  
  if (*(int *)(DAT_0e06dd68 + 0x140) == 1) {
    *(undefined4 *)(DAT_0e06dd68 + 0x140) = 0;
    FUN_0e072a7c();
    iVar4 = DAT_0e06dd74;
    pbVar3 = DAT_0e06dd6c;
    bVar1 = *DAT_0e06dd6c;
    bVar2 = *DAT_0e06dd70;
    *DAT_0e06dd6c = bVar1 + 1;
    if ((byte)(bVar1 + 1) < bVar2) {
      if (*(char *)((uint)*(byte *)(iVar4 + 4) * 0xe9 + iVar4 + 0x19) != '\0') goto LAB_0e06dd50;
    }
    else {
      *pbVar3 = 0;
      FUN_0e0692dc();
      bVar1 = *(byte *)((uint)*(byte *)(iVar4 + 4) * 0xe9 + iVar4 + 0x19);
      if (bVar1 != 0) {
        if ((byte)(*DAT_0e06dd78 + 1) < bVar1) {
          *DAT_0e06dd78 = *DAT_0e06dd78 + 1;
          goto LAB_0e06dd50;
        }
        *DAT_0e06dd78 = 0;
      }
    }
    FUN_0e06c2c8(0);
  }
LAB_0e06dd50:
  FUN_0e075858();
  FUN_0e075398();
  return &uStack00000000;
}

