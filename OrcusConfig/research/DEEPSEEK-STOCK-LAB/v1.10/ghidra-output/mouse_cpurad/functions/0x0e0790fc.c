
int FUN_0e0790fc(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  undefined8 uVar3;
  
  iVar2 = *(int *)(param_1 + 0x10);
  FUN_0e085a0a(iVar2 + 200,DAT_0e079178,param_3,param_4,param_4);
  FUN_0e08596a(iVar2 + 0xb0,DAT_0e07917c);
  FUN_0e08586e(iVar2 + 0xf8,0,1);
  iVar1 = FUN_0e07ca8c(DAT_0e079180);
  if (iVar1 == 0) {
    uVar3 = FUN_0e07cab0(3,iVar2);
    if ((((int)uVar3 == 0) &&
        (iVar1 = FUN_0e07d7f0(iVar2 + 0xf8,(int)((ulonglong)uVar3 >> 0x20),DAT_0e079184,0),
        iVar1 == 0)) && (*(char *)(iVar2 + 0xc0) == '\x01')) {
      FUN_0e07caa4();
      iVar1 = FUN_0e079190(iVar2,4,DAT_0e079188);
      if (iVar1 < 0) {
        return iVar1;
      }
      iVar1 = FUN_0e07ca8c(DAT_0e07918c);
      if (iVar1 == 0) {
        return 0;
      }
    }
  }
  return -5;
}

