
void FUN_0e07d0b4(void)

{
  int *piVar1;
  undefined4 uVar2;
  int *piVar3;
  
  *DAT_0e07d160 = 1;
  FUN_0e07d084(3);
  FUN_0e075318();
  FUN_0e07d084(4);
  piVar1 = DAT_0e07d168;
  piVar3 = DAT_0e07d164;
  while (piVar3 < piVar1) {
    FUN_0e07dbd0(*piVar3,piVar3[1],piVar3[2],piVar3[3],piVar3[4],piVar3[5],piVar3[6],piVar3[7],
                 piVar3[8],piVar3[9]);
    *(int **)(*piVar3 + 0x54) = piVar3;
    piVar3 = piVar3 + 0xc;
  }
  FUN_0e07e120();
  uVar2 = DAT_0e07d16c;
  for (piVar3 = DAT_0e07d164; piVar3 < piVar1; piVar3 = piVar3 + 0xc) {
    if (piVar3[0xb] != -1 || piVar3[10] != -1) {
      if (piVar3[10] == 0 && piVar3[0xb] == 0) {
        FUN_0e07e31c();
      }
      else {
        FUN_0e07e670(*piVar3 + 0x18,uVar2);
      }
    }
  }
  FUN_0e07e148();
  FUN_0e06e840();
  *(byte *)(DAT_0e07d170 + 0xc) = *(byte *)(DAT_0e07d170 + 0xc) & 0xfe;
  return;
}

