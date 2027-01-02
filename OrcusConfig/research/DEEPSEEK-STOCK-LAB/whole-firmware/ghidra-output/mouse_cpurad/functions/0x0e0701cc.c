
uint FUN_0e0701cc(undefined4 *param_1,int param_2)

{
  uint uVar1;
  int iVar2;
  undefined1 local_4c [2];
  undefined4 local_4a;
  undefined4 local_46;
  
  if ((param_1 != (undefined4 *)0x0) && (param_2 == 8)) {
    if (*DAT_0e070224 != '\0') {
      uVar1 = FUN_0e06df88(7,param_1);
      return uVar1;
    }
    if ((*DAT_0e070228 == '\x01') && (iVar2 = thunk_FUN_23003f48(param_1,8,8), iVar2 == 8)) {
      local_4a = *param_1;
      local_4c[0] = 8;
      local_46 = param_1[1];
      iVar2 = thunk_FUN_23003fd0(4,local_4c);
      return (uint)(iVar2 == 1);
    }
  }
  return 0;
}

