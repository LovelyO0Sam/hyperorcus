
int FUN_0e0790c4(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  undefined8 uVar3;
  
  iVar2 = *(int *)(param_1 + 0x10);
  FUN_0e08599e(iVar2 + 200,DAT_0e079140,param_3,param_4,param_4);
  FUN_0e0858fe(iVar2 + 0xb0,DAT_0e079144);
  FUN_0e085802(iVar2 + 0xf8,0,1);
  iVar1 = FUN_0e07ca54(DAT_0e079148);
  if (iVar1 == 0) {
    uVar3 = FUN_0e07ca78(3,iVar2);
    if ((((int)uVar3 == 0) &&
        (iVar1 = FUN_0e07d7b8(iVar2 + 0xf8,(int)((ulonglong)uVar3 >> 0x20),DAT_0e07914c,0),
        iVar1 == 0)) && (*(char *)(iVar2 + 0xc0) == '\x01')) {
      FUN_0e07ca6c();
      iVar1 = FUN_0e079158(iVar2,4,DAT_0e079150);
      if (iVar1 < 0) {
        return iVar1;
      }
      iVar1 = FUN_0e07ca54(DAT_0e079154);
      if (iVar1 == 0) {
        return 0;
      }
    }
  }
  return -5;
}

