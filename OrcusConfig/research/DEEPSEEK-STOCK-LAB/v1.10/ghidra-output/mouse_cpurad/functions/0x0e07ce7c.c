
int FUN_0e07ce7c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 *puVar1;
  int iVar2;
  undefined4 uVar3;
  
  puVar1 = DAT_0e07cebc;
  FUN_0e08596a(DAT_0e07cec4,DAT_0e07cec0,param_3,param_4,param_4);
  iVar2 = FUN_0e080ce8(*puVar1);
  if ((iVar2 < 0) && (iVar2 != -0x78)) {
    uVar3 = 5;
  }
  else {
    iVar2 = FUN_0e080d04(*puVar1,DAT_0e07cec8,puVar1[1]);
    if (-1 < iVar2) {
      return iVar2;
    }
    uVar3 = 6;
  }
  FUN_0e085308(uVar3,iVar2,0);
  return iVar2;
}

