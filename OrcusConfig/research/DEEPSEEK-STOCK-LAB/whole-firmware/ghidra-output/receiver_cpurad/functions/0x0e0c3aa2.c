
undefined4 FUN_0e0c3aa2(int param_1,undefined1 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  uint uVar5;
  int unaff_r5;
  int unaff_r6;
  int unaff_r7;
  
  *(char *)(param_1 + 0xc) = (char)param_1;
  *(undefined1 *)(unaff_r7 + 0xd) = param_2;
  uVar4 = *(uint *)(unaff_r6 + 0x34);
  uVar1 = *(undefined4 *)(unaff_r5 + 0x60);
  *(undefined4 *)(*(int *)(unaff_r6 + 0x44) + 0x14) = *(undefined4 *)(unaff_r6 + 0x74);
  if (((unaff_r6 << 1 == 0) || (uVar4 == 0)) || (iVar2 = thunk_FUN_0e0bc9f8(0x18), iVar2 == 0)) {
    uVar1 = 0;
  }
  else {
    uVar3 = thunk_FUN_0e0c2814(iVar2 + 6,0,0x12,iVar2 + 6,param_4);
    uVar5 = uVar4;
    if (0xf < uVar4) {
      uVar5 = 0x10;
    }
    *(char *)(iVar2 + 4) = (char)uVar4;
    *(char *)(iVar2 + 5) = (char)uVar1;
    thunk_FUN_0e0c27fa(uVar3,unaff_r6 << 1,uVar5);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar2);
    uVar1 = 1;
  }
  return uVar1;
}

