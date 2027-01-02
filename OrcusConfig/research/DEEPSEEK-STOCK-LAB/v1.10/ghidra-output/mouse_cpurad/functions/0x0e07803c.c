
undefined4 FUN_0e07803c(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 *puVar1;
  int iVar2;
  
  iVar2 = FUN_0e085ec2(DAT_0e078090,1,0,0,0,0,param_3);
  if ((iVar2 == 0) && (iVar2 = FUN_0e085ec2(DAT_0e078090,1,0), iVar2 == 0)) {
    return 0xffffff8c;
  }
  puVar1 = DAT_0e078094;
  DAT_0e078094[0x100] = 3;
  thunk_FUN_0e085400(0x2d);
  *puVar1 = 1;
  thunk_FUN_0e085400(1);
  puVar1[0xc1] = 1;
  return 0;
}

