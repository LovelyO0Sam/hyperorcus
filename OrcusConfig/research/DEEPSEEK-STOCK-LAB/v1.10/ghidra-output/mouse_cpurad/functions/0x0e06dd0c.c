
undefined1 * FUN_0e06dd0c(void)

{
  byte bVar1;
  byte bVar2;
  byte *pbVar3;
  int iVar4;
  undefined1 uStack00000000;
  
  if (*(int *)(DAT_0e06dd8c + 0x140) == 1) {
    *(undefined4 *)(DAT_0e06dd8c + 0x140) = 0;
    FUN_0e072aa4();
    iVar4 = DAT_0e06dd98;
    pbVar3 = DAT_0e06dd90;
    bVar1 = *DAT_0e06dd90;
    bVar2 = *DAT_0e06dd94;
    *DAT_0e06dd90 = bVar1 + 1;
    if ((byte)(bVar1 + 1) < bVar2) {
      if (*(char *)((uint)*(byte *)(iVar4 + 4) * 0xe9 + iVar4 + 0x19) != '\0') goto LAB_0e06dd74;
    }
    else {
      *pbVar3 = 0;
      FUN_0e0692dc();
      bVar1 = *(byte *)((uint)*(byte *)(iVar4 + 4) * 0xe9 + iVar4 + 0x19);
      if (bVar1 != 0) {
        if ((byte)(*DAT_0e06dd9c + 1) < bVar1) {
          *DAT_0e06dd9c = *DAT_0e06dd9c + 1;
          goto LAB_0e06dd74;
        }
        *DAT_0e06dd9c = 0;
      }
    }
    FUN_0e06c184(0);
  }
LAB_0e06dd74:
  FUN_0e075880();
  FUN_0e0753c0();
  return &uStack00000000;
}

