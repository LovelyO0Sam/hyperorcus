
void FUN_0e073234(undefined4 param_1,undefined4 param_2,undefined4 param_3)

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
  
  uVar7 = DAT_0e073364;
  uVar5 = DAT_0e073360;
  puVar1 = DAT_0e07335c;
  uVar3 = *DAT_0e07335c;
  DAT_0e07335c[1] = 0xffffffff;
  iVar10 = 0;
  iVar4 = FUN_0e08271e(uVar3,uVar7,0x5b,uVar5,param_1,param_2,param_3);
  puVar8 = puVar1;
  while (iVar4 == 0) {
    iVar10 = iVar10 + 1;
    if (iVar10 == 3) {
      iVar4 = FUN_0e0817f2(DAT_0e073378);
      if ((((iVar4 != 0) && (iVar4 = FUN_0e08245e(DAT_0e073378,DAT_0e07337c), iVar4 == 0)) &&
          (iVar4 = FUN_0e0818b2(DAT_0e073378,DAT_0e073380), iVar4 == 0)) &&
         (((iVar4 = FUN_0e0818b2(DAT_0e073378,DAT_0e073384), iVar4 == 0 &&
           (iVar4 = FUN_0e0818b2(DAT_0e073378,DAT_0e073388), iVar4 == 0)) &&
          (iVar4 = FUN_0e0818b2(DAT_0e073378,DAT_0e07338c), iVar4 == 0)))) {
        iVar4 = FUN_0e08163c(DAT_0e073378);
        if (iVar4 != 1) goto LAB_0e07331c;
        iVar4 = FUN_0e081e74(DAT_0e073378,1,DAT_0e073390);
        uVar2 = DAT_0e073398;
        uVar5 = DAT_0e073378;
        if (iVar4 == 0) {
          uVar9 = DAT_0e073394;
          goto LAB_0e07330a;
        }
      }
      break;
    }
    puVar8[0x18] = 0xffffffff;
    if (iVar10 == 1) {
      uVar6 = 0xa3;
      uVar3 = puVar1[0x17];
      uVar5 = DAT_0e07336c;
      uVar7 = DAT_0e073368;
    }
    else {
      uVar6 = 0x14;
      uVar3 = puVar1[0x2e];
      uVar5 = DAT_0e073374;
      uVar7 = DAT_0e073370;
    }
    iVar4 = FUN_0e08271e(uVar3,uVar5,uVar6,uVar7,param_1,param_2,param_3);
    puVar8 = puVar8 + 0x17;
  }
  goto LAB_0e07334e;
LAB_0e07330a:
  if (uVar2 <= uVar9) goto code_r0x0e07330e;
  iVar4 = FUN_0e082086(uVar5,**(undefined4 **)(uVar9 + 4),1);
  if (iVar4 != 0) goto LAB_0e07334e;
  uVar9 = uVar9 + 0x18;
  goto LAB_0e07330a;
code_r0x0e07330e:
  FUN_0e08164a(DAT_0e073378,1,0,0,0);
LAB_0e07331c:
  iVar4 = FUN_0e081e74(DAT_0e073378,0,DAT_0e07339c);
  uVar2 = DAT_0e0733a4;
  uVar5 = DAT_0e073378;
  if (iVar4 == 0) {
    for (uVar9 = DAT_0e0733a0; uVar7 = DAT_0e073378, uVar9 < uVar2; uVar9 = uVar9 + 0x18) {
      iVar4 = FUN_0e082086(uVar5,**(undefined4 **)(uVar9 + 4),0,1);
      if (iVar4 != 0) goto LAB_0e07334e;
    }
    FUN_0e08164a(DAT_0e073378,0,0,0,0);
    iVar4 = FUN_0e0816fc(uVar7);
    if (iVar4 == 0) {
      *DAT_0e0733a8 = uVar7;
    }
  }
LAB_0e07334e:
  do {
    FUN_0e07e2c0(0x291,0);
  } while( true );
}

