
/* WARNING: Removing unreachable block (ram,0x0e06915c) */

undefined4 FUN_0e069104(char *param_1,uint param_2)

{
  undefined4 uVar1;
  int iVar2;
  
  if ((((param_1 == (char *)0x0) || (param_2 < 3)) || (*param_1 != '\0')) || (1 < (byte)param_1[1]))
  {
LAB_0e06910a:
    uVar1 = 0;
  }
  else {
    if (param_1[1] == 0) {
      FUN_0e068a90();
    }
    else {
      iVar2 = FUN_0e06899c(*(undefined1 *)(DAT_0e069160 + 4));
      if ((iVar2 == 0) || (0x5a < (byte)param_1[2] - 10)) goto LAB_0e06910a;
      iVar2 = (uint)(byte)param_1[2] * 1000;
      *DAT_0e069164 = iVar2;
      *DAT_0e069168 = iVar2;
      *DAT_0e06916c = 1;
    }
    uVar1 = 1;
  }
  return uVar1;
}

