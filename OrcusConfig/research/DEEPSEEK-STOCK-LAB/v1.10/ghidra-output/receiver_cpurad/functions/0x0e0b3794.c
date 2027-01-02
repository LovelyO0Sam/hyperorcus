
int FUN_0e0b3794(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 *puVar1;
  uint uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  undefined4 *puVar8;
  int iVar9;
  uint uVar10;
  
  uVar7 = DAT_0e0b38c4;
  uVar5 = DAT_0e0b38c0;
  puVar1 = DAT_0e0b38bc;
  uVar3 = *DAT_0e0b38bc;
  DAT_0e0b38bc[1] = 0xffffffff;
  iVar9 = 0;
  iVar4 = FUN_0e0bf8dc(uVar3,uVar7,0x5b,uVar5,param_1,param_2,param_3);
  puVar8 = puVar1;
  while( true ) {
    if (iVar4 != 0) {
      return iVar4;
    }
    iVar9 = iVar9 + 1;
    if (iVar9 == 3) break;
    puVar8[0x18] = 0xffffffff;
    if (iVar9 == 1) {
      uVar6 = 0xa3;
      uVar3 = puVar1[0x17];
      uVar5 = DAT_0e0b38cc;
      uVar7 = DAT_0e0b38c8;
    }
    else {
      uVar6 = 0x14;
      uVar3 = puVar1[0x2e];
      uVar5 = DAT_0e0b38d4;
      uVar7 = DAT_0e0b38d0;
    }
    iVar4 = FUN_0e0bf8dc(uVar3,uVar5,uVar6,uVar7,param_1,param_2,param_3);
    puVar8 = puVar8 + 0x17;
  }
  iVar4 = FUN_0e0be9b0(DAT_0e0b38dc);
  uVar5 = DAT_0e0b38dc;
  if ((((iVar4 != 0) && (iVar4 = FUN_0e0bf61c(DAT_0e0b38dc,DAT_0e0b38e0), iVar4 == 0)) &&
      (iVar4 = FUN_0e0bea70(uVar5,DAT_0e0b38e4), iVar4 == 0)) &&
     (((iVar4 = FUN_0e0bea70(uVar5,DAT_0e0b38e8), iVar4 == 0 &&
       (iVar4 = FUN_0e0bea70(uVar5,DAT_0e0b38ec), iVar4 == 0)) &&
      (iVar4 = FUN_0e0bea70(uVar5,DAT_0e0b38f0), iVar4 == 0)))) {
    iVar4 = FUN_0e0be7fa(uVar5);
    if (iVar4 == 1) {
      iVar4 = FUN_0e0bf032(uVar5,1,DAT_0e0b38f4);
      uVar2 = DAT_0e0b38fc;
      uVar7 = DAT_0e0b38dc;
      if (iVar4 != 0) {
        return -6;
      }
      for (uVar10 = DAT_0e0b38f8; uVar10 < uVar2; uVar10 = uVar10 + 0x18) {
        iVar4 = FUN_0e0bf244(uVar7,**(undefined4 **)(uVar10 + 4),1);
        if (iVar4 != 0) {
          return -6;
        }
      }
      FUN_0e0be808(DAT_0e0b38dc,1,0,0,0);
    }
    iVar4 = FUN_0e0bf032(DAT_0e0b38dc,0,DAT_0e0b3900);
    uVar2 = DAT_0e0b3908;
    uVar7 = DAT_0e0b38dc;
    if (iVar4 == 0) {
      for (uVar10 = DAT_0e0b3904; uVar10 < uVar2; uVar10 = uVar10 + 0x18) {
        iVar4 = FUN_0e0bf244(uVar7,**(undefined4 **)(uVar10 + 4),0,1);
        if (iVar4 != 0) {
          return -6;
        }
      }
      FUN_0e0be808(DAT_0e0b38dc,0,0,0,0);
      iVar4 = FUN_0e0be8ba(DAT_0e0b38dc);
      if (iVar4 == 0) {
        *DAT_0e0b38d8 = uVar5;
        return 0;
      }
    }
  }
  return -6;
}

