
undefined4 FUN_0e0c3a76(undefined4 param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  uint uVar2;
  uint uVar3;
  int iVar4;
  int unaff_r5;
  int iVar5;
  int unaff_r6;
  undefined4 uVar6;
  int iVar7;
  undefined4 uVar8;
  
  iVar7 = *(int *)(unaff_r5 + 0x74);
  iVar4 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r5 + 0x74) = unaff_r6;
  *(char *)(iVar4 + 1) = (char)unaff_r5;
  *(short *)(param_2 + unaff_r5) = (short)iVar7;
  *(undefined4 *)(iVar4 + 0x20) = 0x72;
  iVar5 = *(int *)(unaff_r6 + 0x14);
  *(int *)(iVar5 + 0x44) = iVar4;
  *(char *)(iVar4 + 0xd) = (char)param_4;
  *(char *)(iVar5 + 0x18) = (char)iVar5;
  SysTick = 0x30;
  *(char *)(iVar7 + 0xd) = (char)param_2;
  uVar8 = *(undefined4 *)(unaff_r6 + 0x74);
  uVar2 = *(uint *)(unaff_r6 + 0x34);
  uVar1 = *(undefined4 *)(iVar5 + 0x60);
  iVar5 = *(int *)(unaff_r6 + 0x44);
  uVar6 = *(undefined4 *)(iVar4 + 0x44);
  *(undefined4 *)(iVar5 + 0x14) = uVar8;
  if (((unaff_r6 << 1 == 0) || (uVar2 == 0)) || (iVar7 = thunk_FUN_0e0bc9f8(0x18), iVar7 == 0)) {
    uVar1 = 0;
  }
  else {
    uVar6 = thunk_FUN_0e0c2814(iVar7 + 6,0,0x12,iVar7 + 6,param_4,iVar4,iVar5,uVar6,uVar8);
    uVar3 = uVar2;
    if (0xf < uVar2) {
      uVar3 = 0x10;
    }
    *(char *)(iVar7 + 4) = (char)uVar2;
    *(char *)(iVar7 + 5) = (char)uVar1;
    thunk_FUN_0e0c27fa(uVar6,unaff_r6 << 1,uVar3);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar7);
    uVar1 = 1;
  }
  return uVar1;
}

