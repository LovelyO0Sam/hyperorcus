
undefined4 FUN_230032b0(void)

{
  undefined4 in_r3;
  
  FUN_23004dbc(0,DAT_230032cc + 1,*DAT_230032cc,in_r3,in_r3);
  if (*(code **)(DAT_230032d0 + 0x44) != (code *)0x0) {
    (**(code **)(DAT_230032d0 + 0x44))();
  }
  return 1;
}

