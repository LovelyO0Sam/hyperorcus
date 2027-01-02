
undefined4 FUN_0e07430c(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 local_1c;
  undefined4 uStack_18;
  int local_14;
  
  local_1c = DAT_0e074384;
  uStack_18 = 0x200;
  local_14 = param_1;
  iVar1 = FUN_0e07bfd0(DAT_0e07438c,&local_1c,DAT_0e074388);
  if (iVar1 != DAT_0e074390) {
    FUN_0e080a08(DAT_0e074394,iVar1);
  }
  FUN_0e075850(0x28,0xfffffffc,0);
  uVar2 = DAT_0e07439c;
  *DAT_0e074398 = param_1;
  FUN_0e08134c(0x2c,0xfffffffc,uVar2,param_1,0);
  FUN_0e07580c(0x2c);
  iVar1 = FUN_0e07c450(DAT_0e0743a0);
  if (iVar1 == DAT_0e074390) {
    uVar2 = 0;
    *DAT_0e0743a8 = param_1 + 0xc;
  }
  else {
    FUN_0e080a08(DAT_0e0743a4);
    uVar2 = 0xfffffff2;
  }
  return uVar2;
}

