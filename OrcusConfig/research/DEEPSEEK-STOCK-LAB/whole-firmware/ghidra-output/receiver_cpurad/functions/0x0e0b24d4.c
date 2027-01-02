
void FUN_0e0b24d4(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  int iVar2;
  undefined1 uVar3;
  int local_c;
  
  uVar1 = DAT_0e0b2510;
  if (*DAT_0e0b250c == '\0') {
    uVar3 = 8;
  }
  else {
    uVar3 = 9;
  }
  local_c = (uint)CONCAT21((short)((uint)param_2 >> 0x10),uVar3) << 8;
  while (iVar2 = FUN_0e0bb370(uVar1,&local_c,0,0,param_1), iVar2 != 0) {
    FUN_0e0bc250(0x3f,0);
  }
  return;
}

