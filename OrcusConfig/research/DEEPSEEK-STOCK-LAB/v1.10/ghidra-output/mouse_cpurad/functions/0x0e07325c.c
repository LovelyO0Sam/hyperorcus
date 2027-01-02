
void FUN_0e07325c(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 *puVar1;
  uint uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  undefined4 *puVar8;
  uint uVar9;
  int iVar10;
  
  uVar7 = DAT_0e07338c;
  uVar5 = DAT_0e073388;
  puVar1 = DAT_0e073384;
  uVar3 = *DAT_0e073384;
  DAT_0e073384[1] = 0xffffffff;
  iVar10 = 0;
  iVar4 = FUN_0e08278a(uVar3,uVar7,0x5b,uVar5,param_1,param_2,param_3);
  puVar8 = puVar1;
  while (iVar4 == 0) {
    iVar10 = iVar10 + 1;
    if (iVar10 == 3) {
      iVar4 = FUN_0e08185e(DAT_0e0733a0);
      if ((((iVar4 != 0) && (iVar4 = FUN_0e0824ca(DAT_0e0733a0,DAT_0e0733a4), iVar4 == 0)) &&
          (iVar4 = FUN_0e08191e(DAT_0e0733a0,DAT_0e0733a8), iVar4 == 0)) &&
         (((iVar4 = FUN_0e08191e(DAT_0e0733a0,DAT_0e0733ac), iVar4 == 0 &&
           (iVar4 = FUN_0e08191e(DAT_0e0733a0,DAT_0e0733b0), iVar4 == 0)) &&
          (iVar4 = FUN_0e08191e(DAT_0e0733a0,DAT_0e0733b4), iVar4 == 0)))) {
        iVar4 = FUN_0e0816a8(DAT_0e0733a0);
        if (iVar4 != 1) goto LAB_0e073344;
        iVar4 = FUN_0e081ee0(DAT_0e0733a0,1,DAT_0e0733b8);
        uVar2 = DAT_0e0733c0;
        uVar5 = DAT_0e0733a0;
        if (iVar4 == 0) {
          uVar9 = DAT_0e0733bc;
          goto LAB_0e073332;
        }
      }
      break;
    }
    puVar8[0x18] = 0xffffffff;
    if (iVar10 == 1) {
      uVar6 = 0xa3;
      uVar3 = puVar1[0x17];
      uVar5 = DAT_0e073394;
      uVar7 = DAT_0e073390;
    }
    else {
      uVar6 = 0x14;
      uVar3 = puVar1[0x2e];
      uVar5 = DAT_0e07339c;
      uVar7 = DAT_0e073398;
    }
    iVar4 = FUN_0e08278a(uVar3,uVar5,uVar6,uVar7,param_1,param_2,param_3);
    puVar8 = puVar8 + 0x17;
  }
  goto LAB_0e073376;
LAB_0e073332:
  if (uVar2 <= uVar9) goto code_r0x0e073336;
  iVar4 = FUN_0e0820f2(uVar5,**(undefined4 **)(uVar9 + 4),1);
  if (iVar4 != 0) goto LAB_0e073376;
  uVar9 = uVar9 + 0x18;
  goto LAB_0e073332;
code_r0x0e073336:
  FUN_0e0816b6(DAT_0e0733a0,1,0,0,0);
LAB_0e073344:
  iVar4 = FUN_0e081ee0(DAT_0e0733a0,0,DAT_0e0733c4);
  uVar2 = DAT_0e0733cc;
  uVar5 = DAT_0e0733a0;
  if (iVar4 == 0) {
    for (uVar9 = DAT_0e0733c8; uVar7 = DAT_0e0733a0, uVar9 < uVar2; uVar9 = uVar9 + 0x18) {
      iVar4 = FUN_0e0820f2(uVar5,**(undefined4 **)(uVar9 + 4),0,1);
      if (iVar4 != 0) goto LAB_0e073376;
    }
    FUN_0e0816b6(DAT_0e0733a0,0,0,0,0);
    iVar4 = FUN_0e081768(uVar7);
    if (iVar4 == 0) {
      *DAT_0e0733d0 = uVar7;
    }
  }
LAB_0e073376:
  do {
    FUN_0e07e2f8(0x291,0);
  } while( true );
}

