
undefined4 FUN_0e06da08(void)

{
  undefined4 uVar1;
  int iVar2;
  
  FUN_0e075828(0x1a5);
  FUN_0e06d9a8();
  uVar1 = DAT_0e06da90;
  iVar2 = *DAT_0e06da8c;
  *(undefined4 *)(iVar2 + 0x500) = 0;
  *(undefined4 *)(iVar2 + 0x308) = uVar1;
  FUN_0e08047e(3);
  FUN_0e06d790(3,1,1,0);
  FUN_0e08047e(5);
  FUN_0e06d790(5,1,1,0);
  FUN_0e06d790(6,0,0,0);
  FUN_0e08047e(7);
  FUN_0e06d790(7,1,1,0);
  FUN_0e0804ae(3,0);
  FUN_0e0804ae(5,0);
  FUN_0e0804da(DAT_0e06da94,0);
  *DAT_0e06da98 = 0;
  *DAT_0e06da9c = 0;
  return 1;
}

