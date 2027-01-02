
undefined4 FUN_0e06d9e4(void)

{
  undefined4 uVar1;
  int iVar2;
  
  FUN_0e075800(0x1a5);
  FUN_0e06d984();
  uVar1 = DAT_0e06da6c;
  iVar2 = *DAT_0e06da68;
  *(undefined4 *)(iVar2 + 0x500) = 0;
  *(undefined4 *)(iVar2 + 0x308) = uVar1;
  FUN_0e080412(3);
  FUN_0e06d76c(3,1,1,0);
  FUN_0e080412(5);
  FUN_0e06d76c(5,1,1,0);
  FUN_0e06d76c(6,0,0,0);
  FUN_0e080412(7);
  FUN_0e06d76c(7,1,1,0);
  FUN_0e080442(3,0);
  FUN_0e080442(5,0);
  FUN_0e08046e(DAT_0e06da70,0);
  *DAT_0e06da74 = 0;
  *DAT_0e06da78 = 0;
  return 1;
}

