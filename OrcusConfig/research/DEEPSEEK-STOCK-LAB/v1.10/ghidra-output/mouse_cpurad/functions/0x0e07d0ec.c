
void FUN_0e07d0ec(void)

{
  int *piVar1;
  undefined4 uVar2;
  int *piVar3;
  
  *DAT_0e07d198 = 1;
  FUN_0e07d0bc(3);
  FUN_0e075340();
  FUN_0e07d0bc(4);
  piVar1 = DAT_0e07d1a0;
  piVar3 = DAT_0e07d19c;
  while (piVar3 < piVar1) {
    FUN_0e07dc08(*piVar3,piVar3[1],piVar3[2],piVar3[3],piVar3[4],piVar3[5],piVar3[6],piVar3[7],
                 piVar3[8],piVar3[9]);
    *(int **)(*piVar3 + 0x54) = piVar3;
    piVar3 = piVar3 + 0xc;
  }
  FUN_0e07e158();
  uVar2 = DAT_0e07d1a4;
  for (piVar3 = DAT_0e07d19c; piVar3 < piVar1; piVar3 = piVar3 + 0xc) {
    if (piVar3[0xb] != -1 || piVar3[10] != -1) {
      if (piVar3[10] == 0 && piVar3[0xb] == 0) {
        FUN_0e07e354();
      }
      else {
        FUN_0e07e6a8(*piVar3 + 0x18,uVar2);
      }
    }
  }
  FUN_0e07e180();
  FUN_0e06e864();
  *(byte *)(DAT_0e07d1a8 + 0xc) = *(byte *)(DAT_0e07d1a8 + 0xc) & 0xfe;
  return;
}

