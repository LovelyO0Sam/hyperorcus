
undefined4 FUN_0e0c3ab2(undefined1 param_1,int param_2,uint param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  uint uVar3;
  int unaff_r5;
  undefined4 unaff_r7;
  
  *(undefined4 *)(unaff_r5 + 0x14) = unaff_r7;
  if (((param_2 == 0) || (param_3 == 0)) || (iVar2 = thunk_FUN_0e0bc9f8(0x18), iVar2 == 0)) {
    uVar1 = 0;
  }
  else {
    uVar1 = thunk_FUN_0e0c2814(iVar2 + 6,0,0x12,iVar2 + 6,param_4);
    uVar3 = param_3;
    if (0xf < param_3) {
      uVar3 = 0x10;
    }
    *(char *)(iVar2 + 4) = (char)param_3;
    *(undefined1 *)(iVar2 + 5) = param_1;
    thunk_FUN_0e0c27fa(uVar1,param_2,uVar3);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar2);
    uVar1 = 1;
  }
  return uVar1;
}

