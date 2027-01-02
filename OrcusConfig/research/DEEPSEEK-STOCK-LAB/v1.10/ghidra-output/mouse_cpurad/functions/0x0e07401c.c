
void FUN_0e07401c(undefined4 param_1,undefined4 param_2,undefined4 param_3,int param_4)

{
  int iVar1;
  char *pcVar2;
  undefined4 uVar3;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  undefined4 extraout_r2;
  
  iVar1 = DAT_0e074090;
  uVar3 = FUN_0e073a64();
  *(undefined4 *)(iVar1 + 0x500) = uVar3;
  *(uint *)(iVar1 + 0x400) = *(uint *)(iVar1 + 0x400) | 0x21;
  *(undefined4 *)(iVar1 + 0xed0) = DAT_0e074094;
  FUN_0e073c98(uVar3,param_3);
  FUN_0e073e18(uVar3,param_2,0);
  pcVar2 = DAT_0e07409c;
  *DAT_0e074098 = extraout_r2;
  *(undefined4 *)(iVar1 + 0x488) = 0x800;
  uVar3 = extraout_r1;
  if ((*pcVar2 == '\0') || (FUN_0e073f50(1), uVar3 = extraout_r1_00, *pcVar2 == '\0')) {
    *(undefined4 *)(iVar1 + 4) = 1;
  }
  else {
    *DAT_0e0740a0 = 1;
  }
  if (param_4 == 0) {
    return;
  }
  FUN_0e07dbfc(DAT_0e0740a8,uVar3,DAT_0e0740a4,0);
  return;
}

