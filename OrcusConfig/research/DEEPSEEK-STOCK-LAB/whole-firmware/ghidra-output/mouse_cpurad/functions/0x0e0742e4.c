
undefined4 FUN_0e0742e4(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 local_1c;
  undefined4 uStack_18;
  int local_14;
  
  local_1c = DAT_0e07435c;
  uStack_18 = 0x200;
  local_14 = param_1;
  iVar1 = FUN_0e07bf98(DAT_0e074364,&local_1c,DAT_0e074360);
  if (iVar1 != DAT_0e074368) {
    FUN_0e08099c(DAT_0e07436c,iVar1);
  }
  FUN_0e075828(0x28,0xfffffffc,0);
  uVar2 = DAT_0e074374;
  *DAT_0e074370 = param_1;
  FUN_0e0812e0(0x2c,0xfffffffc,uVar2,param_1,0);
  FUN_0e0757e4(0x2c);
  iVar1 = FUN_0e07c418(DAT_0e074378);
  if (iVar1 == DAT_0e074368) {
    uVar2 = 0;
    *DAT_0e074380 = param_1 + 0xc;
  }
  else {
    FUN_0e08099c(DAT_0e07437c);
    uVar2 = 0xfffffff2;
  }
  return uVar2;
}

