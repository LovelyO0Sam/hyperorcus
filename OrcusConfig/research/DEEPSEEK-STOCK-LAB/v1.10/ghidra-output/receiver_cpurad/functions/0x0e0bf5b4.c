
undefined4 FUN_0e0bf5b4(int param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  
  iVar1 = *(int *)(param_1 + 0x18);
  iVar2 = *(int *)(iVar1 + 8);
  (**(code **)(iVar2 + 0x3c))();
  FUN_0e0b5e40(param_2);
  (**(code **)(iVar2 + 0x40))(iVar1);
  return 0;
}

