
void FUN_0e06eb74(undefined4 param_1,undefined1 *param_2,undefined4 param_3)

{
  int iVar1;
  int iVar2;
  undefined1 *puVar3;
  undefined1 uVar4;
  undefined4 uVar5;
  int iVar6;
  int extraout_r2;
  int extraout_r2_00;
  longlong lVar7;
  undefined4 uStack_1c;
  undefined4 uStack_18;
  
  *param_2 = 1;
  param_2[1] = (char)param_1;
  uStack_1c = param_2;
  uStack_18 = param_3;
  lVar7 = thunk_FUN_0e07e888();
  uVar5 = FUN_0e0682a8((int)(lVar7 * 1000),(int)((ulonglong)(lVar7 * 1000) >> 0x20),0x7a12,0,param_1
                      );
  iVar1 = DAT_0e06ec90;
  iVar6 = DAT_0e06ec8c;
  FUN_0e080508(param_2 + 2,uVar5);
  iVar2 = DAT_0e06ec94;
  FUN_0e080508(param_2 + 6,*(undefined4 *)(iVar6 + 0x40));
  FUN_0e080508(param_2 + 10,*(undefined4 *)(iVar1 + 0x40),DAT_0e06ec98);
  FUN_0e080508(param_2 + 0xe,*(undefined4 *)(iVar2 + 0x40));
  FUN_0e080508(param_2 + 0x12,*(undefined4 *)(extraout_r2 + 0x40));
  FUN_0e080508(param_2 + 0x16,*(undefined4 *)(iVar6 + 0xc));
  FUN_0e080508(param_2 + 0x1a,*(undefined4 *)(iVar1 + 0xc));
  FUN_0e080508(param_2 + 0x1e,*(undefined4 *)(iVar2 + 0xc));
  FUN_0e080508(param_2 + 0x22,*(undefined4 *)(extraout_r2_00 + 0xc));
  iVar6 = FUN_0e08123a(DAT_0e06ec9c,(int)&uStack_1c + 3);
  uVar5 = DAT_0e06ec9c;
  if (iVar6 == 0) {
    uVar4 = uStack_1c._3_1_;
  }
  else {
    uVar4 = 0xff;
  }
  param_2[0x26] = uVar4;
  iVar6 = FUN_0e081306(uVar5);
  if (iVar6 < 0) {
    uVar4 = 0xff;
  }
  else if (iVar6 < 0xff) {
    uVar4 = (undefined1)iVar6;
  }
  else {
    uVar4 = 0xfe;
  }
  param_2[0x27] = uVar4;
  iVar6 = FUN_0e08123a(DAT_0e06eca0,(int)&uStack_1c + 3);
  uVar5 = DAT_0e06eca0;
  if (iVar6 == 0) {
    uVar4 = uStack_1c._3_1_;
  }
  else {
    uVar4 = 0xff;
  }
  param_2[0x28] = uVar4;
  iVar6 = FUN_0e081306(uVar5);
  puVar3 = DAT_0e06eca4;
  if (iVar6 < 0) {
    uVar4 = 0xff;
  }
  else if (iVar6 < 0xff) {
    uVar4 = (undefined1)iVar6;
  }
  else {
    uVar4 = 0xfe;
  }
  param_2[0x29] = uVar4;
  param_2[0x2a] = *puVar3;
  param_2[0x2b] = (char)*DAT_0e06eca8;
  uVar4 = thunk_EXT_FUN_23000770();
  param_2[0x2c] = uVar4;
  uVar4 = FUN_0e06fff0();
  param_2[0x2d] = uVar4;
  param_2[0x2e] = 0;
  return;
}

