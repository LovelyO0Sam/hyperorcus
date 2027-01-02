
void FUN_0e06c3c4(void)

{
  int *piVar1;
  int iVar2;
  int iVar3;
  undefined1 uVar4;
  int local_20;
  uint local_1c;
  undefined4 local_18;
  undefined4 uStack_14;
  
  iVar2 = FUN_0e08540a(DAT_0e06c49c);
  if (iVar2 == 0) {
LAB_0e06c3d0:
    uVar4 = 4;
  }
  else {
    iVar2 = FUN_0e080396(DAT_0e06c4a8,DAT_0e06c4a4,0x10);
    if (iVar2 == 0) {
      iVar2 = FUN_0e080396(DAT_0e06c4a8,DAT_0e06c4b8,0x10);
      if (iVar2 != 0) {
        iVar3 = FUN_0e06c350();
        iVar2 = DAT_0e06c4bc;
        goto LAB_0e06c3fa;
      }
    }
    else {
      iVar2 = FUN_0e080396(DAT_0e06c4b0,DAT_0e06c4ac,0x60);
      if (iVar2 != 0) {
        uVar4 = 2;
        goto LAB_0e06c3d2;
      }
      iVar3 = FUN_0e06c350();
      iVar2 = DAT_0e06c4b4;
LAB_0e06c3fa:
      piVar1 = DAT_0e06c4c0;
      if (iVar3 == iVar2) {
        FUN_0e080382(DAT_0e06c4c0,0x10);
        local_20 = *piVar1;
        local_1c = piVar1[1];
        if (local_20 != DAT_0e06c4c4) {
          local_20 = DAT_0e06c4c4;
          local_1c = 0;
        }
        if (local_1c < 3) {
          local_1c = local_1c + 1;
          local_18 = 0xffffffff;
          uStack_14 = 0xffffffff;
          iVar2 = FUN_0e06c394(DAT_0e06c4c0,&local_20,0x10);
          if (iVar2 != 0) {
            FUN_0e06e704();
            iVar2 = FUN_0e080396(DAT_0e06c4b0,DAT_0e06c4ac,0x60);
            if (((iVar2 != 0) || (iVar2 = FUN_0e06c394(DAT_0e06c4b0,DAT_0e06c4ac,0x60), iVar2 != 0))
               && ((iVar2 = FUN_0e080396(DAT_0e06c4a8,DAT_0e06c4a4,0x10), iVar2 != 0 ||
                   (iVar2 = FUN_0e06c394(DAT_0e06c4a8,DAT_0e06c4a4,0x10), iVar2 != 0)))) {
              uVar4 = 3;
              goto LAB_0e06c3d2;
            }
            goto LAB_0e06c3d0;
          }
        }
        uVar4 = 5;
        goto LAB_0e06c3d2;
      }
    }
    uVar4 = 1;
  }
LAB_0e06c3d2:
  *DAT_0e06c4a0 = uVar4;
  return;
}

