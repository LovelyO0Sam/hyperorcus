
undefined4 FUN_0e0767c4(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  code *pcVar2;
  
  FUN_0e085e42(DAT_0e0767fc,0xf,param_3,param_4,param_4);
  iVar1 = DAT_0e076800;
  FUN_0e085e42(DAT_0e076804,0xf);
  pcVar2 = *(code **)(*(int *)(iVar1 + 8) + 4);
  if (pcVar2 != (code *)0x0) {
    (*pcVar2)(iVar1,0,DAT_0e076808);
  }
  pcVar2 = *(code **)(*(int *)(iVar1 + 8) + 0x10);
  if (pcVar2 != (code *)0x0) {
    (*pcVar2)(DAT_0e076800,0,1);
  }
  return 0;
}

