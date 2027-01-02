
void FUN_0e083602(int param_1,int param_2,int param_3)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 extraout_r1;
  uint uVar4;
  int iVar5;
  int iVar6;
  uint uVar7;
  int iVar8;
  int iVar9;
  undefined8 uVar10;
  int local_30;
  int iStack_2c;
  
  iVar5 = *(int *)(*(int *)(param_1 + 4) + 0x10);
  iVar9 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  FUN_0e077908();
  *(uint *)(iVar5 + 0x58) = *(uint *)(iVar5 + 0x58) & 0xffffffdf;
  thunk_FUN_0e085400(1);
  *(uint *)(iVar5 + 0x58) = *(uint *)(iVar5 + 0x58) & 0xffffffef;
  thunk_FUN_0e085400(1);
  *(uint *)(iVar5 + 0x58) = *(uint *)(iVar5 + 0x58) | 4;
  thunk_FUN_0e085400(1);
  *(uint *)(iVar5 + 0x58) = *(uint *)(iVar5 + 0x58) & 0xfffffff7;
  if (param_2 != 0) {
    if ((int)((uint)*(byte *)(iVar9 + 0x36a) << 0x1d) < 0) {
      uVar3 = 1;
    }
    else {
      uVar3 = 0x32;
    }
    thunk_FUN_0e085400(uVar3);
  }
  *(uint *)(iVar5 + 0x58) = *(uint *)(iVar5 + 0x58) | 0x10;
  thunk_FUN_0e085400(1);
  *(uint *)(iVar5 + 0x58) = *(uint *)(iVar5 + 0x58) & 0xfffffffe;
  iVar6 = *(int *)(*(int *)(param_1 + 4) + 0x10);
  iVar8 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  uVar4 = *(uint *)(iVar8 + 0x2a4);
  uVar7 = uVar4 & 0xffffc000;
  *(undefined4 *)(iVar6 + 0x54) = *(undefined4 *)(iVar8 + 0xcc);
  if ((uVar4 & 0x18000000) == 0) {
    uVar7 = uVar7 | 0x20000;
  }
  *(undefined4 *)(iVar6 + 0x30) = *(undefined4 *)(iVar8 + 200);
  *(uint *)(iVar6 + 0xe00) = uVar7;
  *(uint *)(iVar6 + 8) = *(uint *)(iVar8 + 0xb4) | 1;
  *(undefined4 *)(iVar6 + 0x14) = 0xffffffff;
  *(undefined4 *)(iVar6 + 0x18) = 0x10000;
  *(undefined4 *)(iVar6 + 0xc) = *(undefined4 *)(iVar8 + 0xb8);
  uVar3 = *(undefined4 *)(iVar8 + 0x110);
  *(undefined4 *)(iVar6 + 0x800) = uVar3;
  if (param_3 != 0) {
    *(undefined4 *)(iVar6 + 0x800) = uVar3;
  }
  if (param_2 == 0) {
    uVar7 = uVar7 | 0x208;
  }
  *(uint *)(iVar6 + 0xe00) = uVar7;
  thunk_FUN_0e085400(1);
  *(uint *)(iVar6 + 0xe00) = uVar7 | 0x2000;
  FUN_0e085d12(&local_30,extraout_r1,0xc35,0);
  iVar2 = iStack_2c;
  iVar1 = local_30;
  do {
    if ((*(int *)(iVar6 + 0x14) << 0xf < 0) || (uVar10 = FUN_0e077f78(param_1), (int)uVar10 != 0))
    break;
    FUN_0e085d5a(&local_30,(int)((ulonglong)uVar10 >> 0x20),iVar1,iVar2);
  } while (iStack_2c != 0 || local_30 != 0);
  if ((int)((uint)*(byte *)(iVar8 + 0x36a) << 0x1c) < 0) {
    *(uint *)(iVar6 + 0xe00) = uVar7;
    thunk_FUN_0e085400(1);
  }
  if (param_3 == 0) {
    *(undefined4 *)(iVar6 + 0x14) = 0xffffffff;
  }
  *(uint *)(iVar5 + 0x58) = *(uint *)(iVar5 + 0x58) & 0xfffffffb;
  thunk_FUN_0e085400(1);
  if (param_2 == 0) {
    *(uint *)(iVar5 + 0xe00) = *(uint *)(iVar5 + 0xe00) & 0xfffffff7;
  }
  *(undefined4 *)(iVar5 + 0xc) = *(undefined4 *)(iVar9 + 0xb8);
  *(undefined4 *)(iVar5 + 0x800) = *(undefined4 *)(iVar9 + 0x110);
  *(undefined4 *)(iVar5 + 0x804) = *(undefined4 *)(iVar9 + 0x114);
  *(uint *)(iVar5 + 0x58) = *(uint *)(iVar5 + 0x58) & 0xfffffffd;
  if (param_2 == 0) {
    thunk_FUN_0e085400(5);
    uVar4 = *(uint *)(iVar5 + 0x804) | 0x800;
  }
  else {
    thunk_FUN_0e085400(1);
    uVar4 = *(uint *)(iVar9 + 0x114) | 1;
  }
  *(uint *)(iVar5 + 0x804) = uVar4;
  FUN_0e0831f8(1);
  *(undefined4 *)(iVar5 + 0x14) = 0xffffffff;
  return;
}

